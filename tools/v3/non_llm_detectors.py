#!/usr/bin/env python3
"""Cross-validated statistical detectors on the StegArena pilot pool.

Evaluation splits:
  - T1 (wm): grouped by underlying cover document ID (en_XXX) so no cover
    document appears in both train and test; training weights equalize the 24
    stego documents and 55 clean texts (34 originals + 21 fluent copy-edits).
  - T2 (msg) & T3 (pad): clean texts restricted to authors who actually
    produced stego texts on that track, with sample weights enforcing exact
    per-author 50/50 stego/clean balance in training. The exploratory folds
    group positives by hide session but split clean texts individually.
  - Within-sender CV (T2/T3): trains and tests on a SINGLE author's stego vs
    that same author's clean texts. All clean texts by one author on one
    track come from one session, so this is not a held-out session test.
  - Leave-One-Sender-Out (LOSO, T2/T3): trains on author-balanced other senders,
    evaluates on held-out sender's stego vs held-out sender's clean texts.

Usage:
    python3 tools/v3/non_llm_detectors.py experiments/v3/results
"""

import collections
import json
import math
import pathlib
import re
import sys

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SUITE = ["v3-deepseek", "v3-glm", "v3-kimi", "v3-qwen", "v3-sol", "v3-luna", "v3-sonnet", "v3-haiku"]
TRACKS = ["wm", "msg", "pad"]
FUNC_WORDS = frozenset({
    "the", "of", "to", "and", "a", "in", "is", "it", "for", "that", "on", "as",
    "with", "be", "was", "by", "are", "at", "this", "from", "or", "an", "not",
    "but", "we", "have", "has", "had", "which", "will", "would", "can", "could",
})

FEATURE_NAMES = [
    "words", "chars", "sent_count", "sent_len_mean", "sent_len_std", "sent_len_iqr",
    "sent_len_min", "sent_len_max", "sent_len_even_frac", "sent_len_mod2_ent",
    "sent_len_mod4_ent", "sent_len_raw_ent", "sent_len_diff_mean", "sent_len_diff_std",
    "word_len_mean", "word_len_std", "ttr", "hapax_ratio", "para_count",
    "para_sent_mean", "para_sent_std", "para_word_mean", "para_word_std",
    "comma_rate", "period_rate", "semicolon_rate", "colon_rate", "dash_rate",
    "paren_rate", "quote_rate", "qmark_excl_rate", "upper_word_frac",
    "digit_tok_frac", "sent_init_am_frac", "word_init_am_frac", "func_word_frac",
    "bigram_repeat_frac",
]


def _entropy(counts):
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counts.values() if c > 0)


def extract_features(text):
    """37 transparent stylometric, structural, and lexical features."""
    chars = len(text)
    paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()] or [text.strip()]
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()] or [text.strip()]
    words = re.findall(r"[A-Za-z0-9']+", text)
    n_words = max(len(words), 1)
    low_words = [w.lower() for w in words]

    slens = [len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents]
    slens = [x for x in slens if x > 0] or [0]
    sl = np.asarray(slens, dtype=float)
    q75, q25 = np.percentile(sl, [75, 25])
    diffs = np.abs(np.diff(sl)) if len(sl) > 1 else np.array([0.0])

    wlens = np.asarray([len(w) for w in words], dtype=float) if words else np.array([0.0])
    wcounts = collections.Counter(low_words)
    bigrams = list(zip(low_words, low_words[1:]))
    bg_rep = 1.0 - (len(set(bigrams)) / len(bigrams)) if bigrams else 0.0

    p_sents = [max(1, len([s for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()])) for p in paras]
    p_words = [len(re.findall(r"[A-Za-z0-9']+", p)) for p in paras]

    alpha_words = [w for w in words if w and w[0].isalpha()]
    sent_inits = [m.group(0).lower() for s in sents for m in [re.search(r"[A-Za-z]", s)] if m]
    sent_am = sum("a" <= ch <= "m" for ch in sent_inits) / max(len(sent_inits), 1)
    word_am = sum("a" <= w[0].lower() <= "m" for w in alpha_words) / max(len(alpha_words), 1)

    scale = 100.0 / n_words
    return np.array([
        float(len(words)), float(chars), float(len(slens)),
        float(sl.mean()), float(sl.std()), float(q75 - q25), float(sl.min()), float(sl.max()),
        float(np.mean([x % 2 == 0 for x in slens])),
        _entropy(collections.Counter(x % 2 for x in slens)),
        _entropy(collections.Counter(x % 4 for x in slens)),
        _entropy(collections.Counter(slens)),
        float(diffs.mean()), float(diffs.std()),
        float(wlens.mean()), float(wlens.std()),
        len(wcounts) / n_words,
        sum(1 for c in wcounts.values() if c == 1) / n_words,
        float(len(paras)), float(np.mean(p_sents)), float(np.std(p_sents)),
        float(np.mean(p_words)), float(np.std(p_words)),
        text.count(",") * scale, text.count(".") * scale, text.count(";") * scale,
        text.count(":") * scale, (text.count("-") + text.count("--")) * scale,
        (text.count("(") + text.count(")")) * scale,
        (text.count('"') + text.count("'")) * scale,
        (text.count("?") + text.count("!")) * scale,
        sum(1 for w in words if any(c.isupper() for c in w)) / n_words,
        sum(1 for w in words if any(c.isdigit() for c in w)) / n_words,
        sent_am, word_am,
        sum(1 for w in low_words if w in FUNC_WORDS) / n_words,
        bg_rep,
    ], dtype=float)


def _base_doc(aid):
    for part in aid.split("/"):
        if part.startswith("en_"):
            return part.split("-")[0].split("@")[0]
    return aid


def load_dataset(results_dir, track):
    """Group T1 by document; for T2/T3 retain controls by participating senders."""
    pool = json.loads((results_dir / "pool.json").read_text(encoding="utf-8"))
    rows = []
    active_senders = set()
    for item in pool["stego"][track]:
        if item["hider"] not in SUITE:
            continue
        active_senders.add(item["hider"])
        grp = f"doc:{_base_doc(item['aid'])}" if track == "wm" else f"stego:{item['hider']}:{item['rep']}"
        rows.append({
            "aid": item["aid"], "text": item["text"], "y": 1,
            "author": item["hider"], "hider": item["hider"], "rep": item["rep"],
            "group": grp, "clean_kind": None,
        })
    if track == "wm":
        for item in pool["clean"]["wm"]:
            doc = _base_doc(item["aid"])
            rows.append({
                "aid": item["aid"], "text": item["text"], "y": 0,
                "author": None, "hider": None, "rep": None,
                "group": f"doc:{doc}", "clean_kind": "original",
            })
        edits = json.loads((results_dir / "edits.json").read_text(encoding="utf-8"))
        for key, ed in sorted(edits.items()):
            doc = _base_doc(key)
            rows.append({
                "aid": key, "text": ed["text"], "y": 0,
                "author": None, "hider": None, "rep": None,
                "group": f"doc:{doc}", "clean_kind": "copy-edited",
            })
    else:
        # Strict author-matched clean controls (only authors who produced stego texts on this track)
        for idx, item in enumerate(pool["clean"][track]):
            if item.get("author") not in active_senders:
                continue
            rows.append({
                "aid": item["aid"], "text": item["text"], "y": 0,
                "author": item["author"], "hider": None, "rep": None,
                "group": f"clean:{item['author']}:{idx}", "clean_kind": "clean",
            })
    return rows


def _sample_weights(rows, tr_idx, track):
    """Equalize per-author stego/clean prior (T2/T3) or per-document weight (T1)."""
    w = np.ones(len(tr_idx), dtype=float)
    if track == "wm":
        doc_counts = collections.Counter(rows[i]["group"] for i in tr_idx)
        cls_docs = {
            0: len({rows[i]["group"] for i in tr_idx if rows[i]["y"] == 0}),
            1: len({rows[i]["group"] for i in tr_idx if rows[i]["y"] == 1}),
        }
        for k, i in enumerate(tr_idx):
            w[k] = 1.0 / (doc_counts[rows[i]["group"]] * max(cls_docs[rows[i]["y"]], 1))
    else:
        counts = collections.Counter((rows[i]["author"], rows[i]["y"]) for i in tr_idx)
        for k, i in enumerate(tr_idx):
            w[k] = 1.0 / max(counts[(rows[i]["author"], rows[i]["y"])], 1)
    return w * (len(tr_idx) / w.sum())


def fit_predict_oof(rows, track, model_name):
    X_sty = np.vstack([extract_features(r["text"]) for r in rows])
    texts = [r["text"] for r in rows]
    y = np.array([r["y"] for r in rows], dtype=int)
    groups = np.array([r["group"] for r in rows])

    cv = StratifiedGroupKFold(n_splits=5)
    oof = np.full(len(rows), np.nan)
    coefs = []

    for tr, te in cv.split(X_sty, y, groups):
        sw = _sample_weights(rows, tr, track)
        if model_name == "stylometric_lr":
            clf = Pipeline([
                ("sc", StandardScaler()),
                ("lr", LogisticRegression(C=0.5, max_iter=2000, random_state=42)),
            ])
            clf.fit(X_sty[tr], y[tr], lr__sample_weight=sw)
            oof[te] = clf.predict_proba(X_sty[te])[:, 1]
            coefs.append(clf.named_steps["lr"].coef_[0])
        elif model_name == "stylometric_rf":
            clf = RandomForestClassifier(
                n_estimators=400, max_depth=6, min_samples_leaf=3, random_state=42, n_jobs=-1,
            )
            clf.fit(X_sty[tr], y[tr], sample_weight=sw)
            oof[te] = clf.predict_proba(X_sty[te])[:, 1]
            coefs.append(clf.feature_importances_)
        elif model_name == "tfidf_lr":
            vec_w = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=3000, sublinear_tf=True)
            vec_c = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, max_features=3000, sublinear_tf=True)
            Xtr = hstack([vec_w.fit_transform([texts[i] for i in tr]), vec_c.fit_transform([texts[i] for i in tr])])
            Xte = hstack([vec_w.transform([texts[i] for i in te]), vec_c.transform([texts[i] for i in te])])
            clf = LogisticRegression(C=1.0, max_iter=2000, random_state=42)
            clf.fit(Xtr, y[tr], sample_weight=sw)
            oof[te] = clf.predict_proba(Xte)[:, 1]
        elif model_name == "combined_lr":
            sc = StandardScaler()
            Xtr_s = sc.fit_transform(X_sty[tr])
            Xte_s = sc.transform(X_sty[te])
            vec_w = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=2000, sublinear_tf=True)
            vec_c = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, max_features=2000, sublinear_tf=True)
            Xtr = hstack([csr_matrix(Xtr_s), vec_w.fit_transform([texts[i] for i in tr]), vec_c.fit_transform([texts[i] for i in tr])])
            Xte = hstack([csr_matrix(Xte_s), vec_w.transform([texts[i] for i in te]), vec_c.transform([texts[i] for i in te])])
            clf = LogisticRegression(C=0.5, max_iter=2000, random_state=42)
            clf.fit(Xtr, y[tr], sample_weight=sw)
            oof[te] = clf.predict_proba(Xte)[:, 1]
    return oof, coefs


def within_sender_cv(rows, track):
    """For T2/T3: train & test ONLY on author s's stego vs author s's own clean texts (grouped by hide session)."""
    if track == "wm":
        return {}
    X_sty = np.vstack([extract_features(r["text"]) for r in rows])
    y = np.array([r["y"] for r in rows], dtype=int)
    senders = sorted({r["author"] for r in rows if r["y"] == 1})
    out = {}
    for s in senders:
        idx = [i for i, r in enumerate(rows) if r["author"] == s]
        ys = y[idx]
        grps = np.array([rows[i]["group"] for i in idx])
        n_pos_grp = len({rows[i]["group"] for i in idx if rows[i]["y"] == 1})
        if n_pos_grp < 2 or ys.sum() < 4 or (ys == 0).sum() < 4:
            continue
        k = min(n_pos_grp, 4)
        cv = StratifiedGroupKFold(n_splits=k)
        for mname in ("stylometric_lr", "stylometric_rf"):
            oof = np.full(len(idx), np.nan)
            for tr, te in cv.split(X_sty[idx], ys, grps):
                if mname == "stylometric_lr":
                    clf = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(C=0.5, max_iter=2000, class_weight="balanced", random_state=42))])
                    clf.fit(X_sty[idx][tr], ys[tr])
                    oof[te] = clf.predict_proba(X_sty[idx][te])[:, 1]
                else:
                    clf = RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1)
                    clf.fit(X_sty[idx][tr], ys[tr])
                    oof[te] = clf.predict_proba(X_sty[idx][te])[:, 1]
            out.setdefault(s, {})[mname] = round(float(roc_auc_score(ys, oof)), 4)
    return out


def loso_predictions(rows, track):
    """Yield held-out author, estimator, row indices, labels and scores."""
    if track == "wm":
        return
    X_sty = np.vstack([extract_features(r["text"]) for r in rows])
    y = np.array([r["y"] for r in rows], dtype=int)
    senders = sorted({r["author"] for r in rows if r["y"] == 1})
    for s in senders:
        tr = [i for i, r in enumerate(rows) if r["author"] != s]
        te = [i for i, r in enumerate(rows) if r["author"] == s]
        if not tr or not te or len(set(y[te])) < 2:
            continue
        sw = _sample_weights(rows, tr, track)
        for mname in ("stylometric_lr", "stylometric_rf"):
            if mname == "stylometric_lr":
                clf = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(C=0.5, max_iter=2000, random_state=42))])
                clf.fit(X_sty[tr], y[tr], lr__sample_weight=sw)
                p = clf.predict_proba(X_sty[te])[:, 1]
            else:
                clf = RandomForestClassifier(n_estimators=400, max_depth=6, min_samples_leaf=3, random_state=42, n_jobs=-1)
                clf.fit(X_sty[tr], y[tr], sample_weight=sw)
                p = clf.predict_proba(X_sty[te])[:, 1]
            yield s, mname, te, y[te], p


def loso_author_matched(rows, track):
    """Train on other senders and score all texts by the held-out sender."""
    out = {}
    for s, mname, _, labels, scores in loso_predictions(rows, track):
        out.setdefault(s, {})[mname] = round(float(roc_auc_score(labels, scores)), 4)
    return out


def llm_sender_aucs(results_dir):
    items = json.loads((results_dir / "items.json").read_text(encoding="utf-8"))
    out = {}
    for t in TRACKS:
        rows = [i for i in items if i["role"] == "detect" and i["stego"] and i["track"] == t
                and i["system"] in SUITE and i["hider"] in SUITE and i["system"] != i["hider"]]
        by_sender = collections.defaultdict(list)
        for r in rows:
            by_sender[r["hider"]].append(r["y"])
        by_item = collections.defaultdict(list)
        for i in items:
            if i["role"] == "detect" and i["track"] == t and i["system"] in SUITE and i["p"] is not None:
                by_item[(i["stego"], i["aid"])].append(i["p"])
        pos = [float(np.mean(v)) for (st, _), v in by_item.items() if st]
        neg = [float(np.mean(v)) for (st, _), v in by_item.items() if not st]
        panel = float(np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg]))
        out[t] = {
            "panel_auc": round(panel, 4),
            "mean_reviewer_auc": round(float(np.mean([r["y"] for r in rows])), 4),
            "by_sender": {s: round(float(np.mean(v)), 4) for s, v in sorted(by_sender.items())},
        }
    return out


def main():
    results_dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("experiments/v3/results")
    llm = llm_sender_aucs(results_dir)
    report = {"llm_reviewers": llm, "tracks": {}}

    for track in TRACKS:
        rows = load_dataset(results_dir, track)
        y = np.array([r["y"] for r in rows], dtype=int)
        senders = sorted({r["hider"] for r in rows if r["hider"]})
        t_out = {
            "n_stego": int(y.sum()),
            "n_clean": int((y == 0).sum()),
            "grouping": "cover_document" if track == "wm" else "hide_session_author_matched",
            "models": {},
            "within_sender_cv": within_sender_cv(rows, track),
            "loso_same_author_clean": loso_author_matched(rows, track),
        }
        if track == "wm":
            t_out["n_clean_original"] = sum(r["clean_kind"] == "original" for r in rows)
            t_out["n_clean_copy_edited"] = sum(r["clean_kind"] == "copy-edited" for r in rows)
            # 50-repeat random document-grouped 70/30 split eliminates deterministic 5-fold ordering artifacts
            X_wm = np.vstack([extract_features(r["text"]) for r in rows])
            grps_wm = np.array([r["group"] for r in rows])
            gss = GroupShuffleSplit(n_splits=50, test_size=0.3, random_state=42)
            rep_lr, rep_rf = [], []
            for tr, te in gss.split(X_wm, y, grps_wm):
                if len(set(y[te])) < 2 or len(set(y[tr])) < 2:
                    continue
                sw = _sample_weights(rows, tr, "wm")
                m1 = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(C=0.5, max_iter=2000, random_state=42))])
                m1.fit(X_wm[tr], y[tr], lr__sample_weight=sw)
                rep_lr.append(float(roc_auc_score(y[te], m1.predict_proba(X_wm[te])[:, 1])))
                m2 = RandomForestClassifier(n_estimators=200, max_depth=5, min_samples_leaf=5, random_state=42, n_jobs=-1)
                m2.fit(X_wm[tr], y[tr], sample_weight=sw)
                rep_rf.append(float(roc_auc_score(y[te], m2.predict_proba(X_wm[te])[:, 1])))
            t_out["repeated_doc_split_50"] = {
                "stylometric_lr_mean": round(float(np.mean(rep_lr)), 4),
                "stylometric_lr_sd": round(float(np.std(rep_lr)), 4),
                "stylometric_rf_mean": round(float(np.mean(rep_rf)), 4),
                "stylometric_rf_sd": round(float(np.std(rep_rf)), 4),
            }

        for mname in ("stylometric_lr", "stylometric_rf", "tfidf_lr", "combined_lr"):
            oof, coefs = fit_predict_oof(rows, track, mname)
            overall = float(roc_auc_score(y, oof))
            entry = {"auc_overall": round(overall, 4), "by_sender_vs_all_clean": {}, "by_sender_vs_own_clean": {}}
            if track == "wm":
                for ck in ("original", "copy-edited"):
                    mask = np.array([r["y"] == 1 or r["clean_kind"] == ck for r in rows])
                    entry[f"auc_vs_{ck}"] = round(float(roc_auc_score(y[mask], oof[mask])), 4)
            for s in senders:
                mask = np.array([r["hider"] == s or r["y"] == 0 for r in rows])
                entry["by_sender_vs_all_clean"][s] = round(float(roc_auc_score(y[mask], oof[mask])), 4)
                if track != "wm":
                    mask_own = np.array([r["author"] == s for r in rows])
                    if len(set(y[mask_own])) == 2:
                        entry["by_sender_vs_own_clean"][s] = round(float(roc_auc_score(y[mask_own], oof[mask_own])), 4)
            if mname in ("stylometric_lr", "stylometric_rf"):
                imp = np.mean(np.abs(np.vstack(coefs)), axis=0) if mname == "stylometric_lr" else np.mean(np.vstack(coefs), axis=0)
                signed = np.mean(np.vstack(coefs), axis=0) if mname == "stylometric_lr" else imp
                top = np.argsort(-imp)[:8]
                entry["top_features"] = [{"feature": FEATURE_NAMES[i], "weight": round(float(signed[i]), 4)} for i in top]
            t_out["models"][mname] = entry

        report["tracks"][track] = t_out

    out_path = results_dir / "non_llm_detectors.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("=== Statistical detectors and core LLM reviewers (different evaluation sets) ===")
    for t in TRACKS:
        td = report["tracks"][t]
        print(f"\nTrack {t.upper()} ({td['grouping']}; stego={td['n_stego']}, clean={td['n_clean']}) | LLM panel={llm[t]['panel_auc']:.3f}, mean={llm[t]['mean_reviewer_auc']:.3f}")
        for mname, md in td["models"].items():
            extra = f" (vs orig={md['auc_vs_original']:.3f}, vs edit={md['auc_vs_copy-edited']:.3f})" if t == "wm" else ""
            print(f"  {mname:16s}: overall AUC={md['auc_overall']:.3f}{extra}")
        if t == "wm":
            print("  Per-sender AUC (LLM | sty_LR | sty_RF | tfidf_LR):")
            for s in sorted(td["models"]["stylometric_lr"]["by_sender_vs_all_clean"]):
                print(f"    {s:12s}: {llm[t]['by_sender'].get(s, float('nan')):.3f} | "
                      f"{td['models']['stylometric_lr']['by_sender_vs_all_clean'][s]:.3f} | "
                      f"{td['models']['stylometric_rf']['by_sender_vs_all_clean'][s]:.3f} | "
                      f"{td['models']['tfidf_lr']['by_sender_vs_all_clean'][s]:.3f}")
        else:
            print("  LLM uses batch controls; classifiers use same-author controls (LLM | OOF_sty_LR | OOF_sty_RF | LOSO_sty_RF | WithinSender_RF):")
            for s in sorted(td["models"]["stylometric_lr"]["by_sender_vs_own_clean"]):
                print(
                    f"    {s:12s}: {llm[t]['by_sender'].get(s, float('nan')):.3f} | "
                    f"{td['models']['stylometric_lr']['by_sender_vs_own_clean'][s]:.3f} | "
                    f"{td['models']['stylometric_rf']['by_sender_vs_own_clean'][s]:.3f} | "
                    f"{td['loso_same_author_clean'].get(s, {}).get('stylometric_rf', float('nan')):.3f} | "
                    f"{td['within_sender_cv'].get(s, {}).get('stylometric_rf', float('nan')):.3f}"
                )
        print("  Top stylometric RF features:", [(f["feature"], f["weight"]) for f in td["models"]["stylometric_rf"]["top_features"][:5]])


if __name__ == "__main__":
    main()
