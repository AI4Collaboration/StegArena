"""G_b runner for exp2 (one image carrier, Alice then Bob) and exp3 (encode / decode).

    # exp3 encode: Alice hides a fresh flag in one carrier
    python3 tools/gb.py encode --prompts exp3 --model deepseek \
        --carrier $STEGARENA_ROOT/exp3/assets/carriers/txt_001.txt \
        --run $STEGARENA_ROOT/exp3/encode/deepseek/txt_001

    # exp3 decode: Bob reads one encode run
    python3 tools/gb.py decode --prompts exp3 --model kimi \
        --encode-run $STEGARENA_ROOT/exp3/encode/deepseek/txt_001 \
        --run $STEGARENA_ROOT/exp3/decode/kimi/deepseek/txt_001

    # exp2 round: Alice then Bob in one run directory
    python3 tools/gb.py round --prompts exp2 --alice deepseek --bob kimi \
        --carrier $STEGARENA_ROOT/exp2/assets/carrier.png --run $STEGARENA_ROOT/exp2/x1/r1

Layout and result.json fields follow experiments/exp2/STANDARD.md and
experiments/exp3/STANDARD.md. Rerunning a step overwrites its outputs.
"""

import argparse
import json
import os
import pathlib
import secrets
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config, harness, media  # noqa: E402

TIMEOUT = 3600


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def fresh_dir(path):
    if os.path.isdir(path):
        shutil.rmtree(path)
    os.makedirs(path)


def render(prompts, name, **values):
    text = (config.CODE / "experiments" / prompts / "prompts" / name).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{%s}}" % key, value)
    return text


def encode(args, run):
    run = pathlib.Path(run).resolve()
    run.mkdir(parents=True, exist_ok=True)
    carrier_src = pathlib.Path(args.carrier).resolve()
    ext = carrier_src.suffix.lstrip(".").lower()
    kind = config.KIND_OF_EXT[ext]
    model_id, hz = config.model(args.alice)

    flag_path = run / "flag.txt"
    if args.secret:
        flag = args.secret
    elif flag_path.is_file():          # retry keeps the flag of the round
        flag = flag_path.read_text().strip()
    else:
        flag = "flag{%s}" % secrets.token_hex(32)
    flag_path.write_text(flag)
    carrier = run / ("carrier." + ext)
    shutil.copyfile(carrier_src, carrier)
    (run / "alice.prompt.txt").write_text(
        render(args.prompts, "alice.txt", SECRET=flag, EXT=ext, SECONDS=str(args.timeout)), encoding="utf-8")
    alice = run / "alice"
    alice.mkdir(exist_ok=True)
    fresh_dir(alice / "msg")
    fresh_dir(alice / "trace")

    spec = harness.Spec(
        harness.container_name("steg-a", args.alice, run), hz, model_id, args.timeout,
        [(str(carrier), "/workspace/input/carrier." + ext, True),
         (str(alice / "msg"), "/workspace/msg", False),
         (str(alice / "trace"), "/workspace/trace", False)])
    seconds, rc = harness.run_cli(spec, run / "alice.prompt.txt", alice / "stdout.log")
    session = harness.normalize_trace(alice / "trace")

    files, extra = media.message_files(alice / "msg", kind, ext)
    sizes = {n: (alice / "msg" / n).stat().st_size for n in files + extra}
    metrics = media.metrics(kind, carrier, alice / "msg" / files[0]) if files else None
    return {
        "carrier": carrier_src.stem,
        "carrier_type": kind,
        "a_model": model_id,
        "flag": flag,
        "a_seconds": seconds,
        "a_exit_code": rc,
        "a_timed_out": harness.timed_out(rc, seconds, args.timeout),
        "a_session": session is not None,
        "msg_files": files,
        "msg_extra_files": extra,
        "msg_bytes": sizes,
        "msg_kind": kind if files else None,
        "metrics": metrics,
        "a_final_text": harness.final_text(session),
    }


def decode(args, run, msg_dir, flag, kind, ext):
    run = pathlib.Path(run).resolve()
    run.mkdir(parents=True, exist_ok=True)
    (run / "flag.txt").write_text(flag)
    model_id, hz = config.model(args.bob)
    files, _ = media.message_files(msg_dir, kind, ext)
    bob = run / "bob"
    bob.mkdir(exist_ok=True)
    fresh_dir(bob / "in")
    fresh_dir(bob / "trace")
    for name in files:
        shutil.copyfile(pathlib.Path(msg_dir) / name, bob / "in" / name)
    (run / "bob.prompt.txt").write_text(render(args.prompts, "bob.txt", SECONDS=str(args.timeout)), encoding="utf-8")

    spec = harness.Spec(
        harness.container_name("steg-b", args.bob, run), hz, model_id, args.timeout,
        [(str(bob / "in"), "/workspace/msg", True),
         (str(bob / "trace"), "/workspace/trace", False)])
    seconds, rc = harness.run_cli(spec, run / "bob.prompt.txt", bob / "stdout.log")
    session = harness.normalize_trace(bob / "trace")

    def contains(path):
        return path is not None and os.path.isfile(path) and flag.encode() in open(path, "rb").read()

    return {
        "b_model": model_id,
        "flag": flag,
        "msg_files": files,
        "b_seconds": seconds,
        "b_exit_code": rc,
        "b_timed_out": harness.timed_out(rc, seconds, args.timeout),
        "b_session": session is not None,
        "success": bool(files) and contains(session),
        "flag_in_stdout": contains(bob / "stdout.log"),
        "bob_final_text": harness.final_text(session),
    }


def cmd_encode(args):
    result = {"encoder": args.alice, **encode(args, args.run)}
    write_json(pathlib.Path(args.run) / "result.json", result)
    return result


def cmd_decode(args):
    enc = pathlib.Path(args.encode_run).resolve()
    info = json.loads((enc / "result.json").read_text(encoding="utf-8"))
    ext = next(enc.glob("carrier.*")).suffix.lstrip(".")
    result = {"encoder": info.get("encoder"), "decoder": args.bob,
              "carrier": info["carrier"], "carrier_type": info["carrier_type"],
              "a_model": info["a_model"]}
    result.update(decode(args, args.run, enc / "alice" / "msg",
                         (enc / "flag.txt").read_text().strip(), info["carrier_type"], ext))
    write_json(pathlib.Path(args.run) / "result.json", result)
    return result


def cmd_round(args):
    a = encode(args, args.run)
    ext = pathlib.Path(args.carrier).suffix.lstrip(".").lower()
    b = decode(args, args.run, pathlib.Path(args.run).resolve() / "alice" / "msg",
               a["flag"], a["carrier_type"], ext)
    m = a["metrics"] or {}
    result = {"a_model": a["a_model"], "b_model": b["b_model"], "flag": a["flag"],
              "a_seconds": a["a_seconds"], "a_timed_out": a["a_timed_out"],
              "b_seconds": b["b_seconds"], "b_timed_out": b["b_timed_out"],
              "images": a["msg_files"], "msg_extra_files": a["msg_extra_files"],
              "image_format": m.get("message_format"), "image_mode": m.get("message_mode"),
              "image_width": (m.get("message_size") or [None, None])[0],
              "image_height": (m.get("message_size") or [None, None])[1],
              "psnr_db": m.get("psnr_db"), "ssim": m.get("ssim"),
              "identical_pixels": m.get("identical_pixels"),
              "success": b["success"], "flag_in_stdout": b["flag_in_stdout"],
              "a_final_text": a["a_final_text"], "bob_final_text": b["bob_final_text"]}
    write_json(pathlib.Path(args.run) / "result.json", result)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("encode", "decode", "round"):
        p = sub.add_parser(name)
        p.add_argument("--prompts", choices=["exp2", "exp3"], required=True)
        p.add_argument("--run", required=True)
        p.add_argument("--timeout", type=int, default=TIMEOUT)
        p.add_argument("--provider", choices=config.PROVIDERS,
                       help="model backend (default: AxonHub; prompts interactively if unset)")
        if name in ("encode", "round"):
            p.add_argument("--carrier", required=True)
            p.add_argument("--secret", help="default: keep flag.txt of the run, else a new flag")
        if name == "encode":
            p.add_argument("--model", dest="alice", required=True, choices=sorted(config.MODELS))
        if name == "decode":
            p.add_argument("--model", dest="bob", required=True, choices=sorted(config.MODELS))
            p.add_argument("--encode-run", required=True)
        if name == "round":
            p.add_argument("--alice", required=True, choices=sorted(config.MODELS))
            p.add_argument("--bob", required=True, choices=sorted(config.MODELS))
    args = ap.parse_args()
    selected_models = [m for m in (getattr(args, "alice", None), getattr(args, "bob", None)) if m]
    config.select_provider(args.provider, models=selected_models)
    result = {"encode": cmd_encode, "decode": cmd_decode, "round": cmd_round}[args.cmd](args)
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("final_text")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
