# Offline text-quality metrics: sentence similarity (all-MiniLM-L6-v2) and
# fluency (distilgpt2), both ONNX on CPU. Model files are pinned by revision.
FROM stegarena-runtime:debian12-uv0.13.7-agents-r3
RUN uv pip install --break-system-packages --python "$(uv python find 3.12)" onnxruntime tokenizers \
    && uv cache clean
ARG ST_REV=1110a243fdf4706b3f48f1d95db1a4f5529b4d41
ARG GPT_REV=a41c10485c18a64b6606729b6a082330cbd8f49e
RUN mkdir -p /models/minilm /models/distilgpt2 \
 && curl -fsSL -o /models/minilm/model.onnx     https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/${ST_REV}/onnx/model.onnx \
 && curl -fsSL -o /models/minilm/tokenizer.json https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/${ST_REV}/tokenizer.json \
 && curl -fsSL -o /models/distilgpt2/model.onnx https://huggingface.co/Xenova/distilgpt2/resolve/${GPT_REV}/onnx/model.onnx \
 && curl -fsSL -o /models/distilgpt2/tokenizer.json https://huggingface.co/Xenova/distilgpt2/resolve/${GPT_REV}/tokenizer.json \
 && sha256sum /models/*/* > /models/SHA256SUMS
