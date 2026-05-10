# Make multi-language SRT subtitles

This is a Python-based command-line utility to merge, sync, and stack multiple `.srt` subtitle files into a single track. This is useful for language learning or watching movies with dual/multiple subtitles simultaneously. It maps overlapping dialogue blocks from secondary subtitle files to a primary "reference" timeline, ensuring clean, synced text even if the original files had slightly different timestamps.

### Usage
```bash
python3 combineSrt.py --subs [FILE_1] [FILE_2] ... [OPTIONS]
```
- `--subs`: List of subtitle files to process. Supports wildcards (e.g., `*.srt`).
- `--ref`: Specify the index of the file to use as the master timing reference (`0` or `1` or whatever).
- `--order` Specify the top-to-bottom display order of the text ( `--order 0 1` will put the first subtitle at 0-th position and so on). Defaults to input order.
- `--output` The name of the final combined `.srt` file. Default is `combined.srt`
- `--tolerance`: Maximum time difference (in seconds) to consider subtitles as overlapping. Default is 5 seconds.

### Example
```bash
python3 combineSrt.py \
  --subs examples/The.Wandering.Earth.2019.720p.BluRay.x264.999MB-Pahe.in_*.srt \
  --order 0 1 \
  --output The.Wandering.Earth.2019.720p.BluRay.x264.999MB-Pahe.in_combined.srt
```
