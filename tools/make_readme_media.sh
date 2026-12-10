#!/usr/bin/env bash
# Cuts the README media in docs/media from the showcase captures.
# The captures are not in the repository; they live in SHOWCASE (default: the folder next to mash-ups).
# Needs ffmpeg (with libwebp) on PATH. Usage: tools/make_readme_media.sh [showcase-folder]
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
SHOWCASE="${1:-$HERE/../showcase}"
OUT="$HERE/docs/media"
mkdir -p "$OUT"

# clip NAME SOURCE START DURATION WIDTH QUALITY [EXTRA_FILTER]  -> animated WebP, 15 fps, no sound.
# Widths are the source's own (1280 for the 1280x720 flashlight take, 1920 for the side-by-side power armor clip)
# or 1280 for the 1080p captures, so the README stays sharp on a high-density screen.
clip() {
  local name="$1" src="$SHOWCASE/$2" ss="$3" t="$4" w="$5" q="$6" pre="${7:-}"
  local f="${pre:+$pre,}fps=15,scale=$w:-2:flags=lanczos"
  ffmpeg -v error -y -ss "$ss" -t "$t" -i "$src" -vf "$f" -an \
    -c:v libwebp -quality "$q" -compression_level 4 -loop 0 "$OUT/$name.webp"
  echo "$name.webp $(du -k "$OUT/$name.webp" | cut -f1) KB"
}

# Third-person fight with three geckos: run, aim over the shoulder, shoot.
clip hero-gecko-fight reference/wildcard/s3/fight/fight.mp4 0 17 1280 82
# Over-the-shoulder aim: walk, draw, aim, shoulder swap.
clip aim-camera reference/wildcard/s2b/clip/S2b-clip.mp4 9 15 1280 82
# NPC squad behaviour (F10): a ganger group weighs its odds and falls back.
# The review video has captions in the top 120 px; they are cropped away.
clip squad-fallback reference/wildcard/f3/step6b/review_step6.mp4 27 10 1280 82 "crop=1920:960:0:120"
# Play session of 2026-12-10 (pad): a night fight with the rival and flank notices, and a rifle from cover.
clip night-fight play-20261210/take2.mkv 336 12 1280 82
clip cover-aim play-20261210/take1.mkv 421 15 1280 82
# Reach light for Pointlight Pip-Light at night.
clip flashlight-reach reference/wildcard/f9/reach/take/3g-turn.mp4 0 12 1280 82
# Power armor camera (left) against the vault suit camera (right).
clip power-armor-camera reference/wildcard/p1/p1_clips.mp4 0 10 1920 82

# Glove fix: four outfits from the before/after sheet (tiles are 400x270 on a 412x270 grid, label on top):
# Enclave Officer Uniform, Enclave Scientist Outfit, Armor of the 87th Tribe, Sheriff's Duster.
ffmpeg -v error -y -i "$SHOWCASE/reference/wildcard/g1/sweep_before_after.png" -filter_complex \
  "[0]split=4[a][b][c][d];[a]crop=400:270:0:0[t1];[b]crop=400:270:412:0[t2];[c]crop=400:270:1236:0[t3];[d]crop=400:270:0:270[t4];[t1][t2][t3][t4]hstack=4" \
  -q:v 3 "$OUT/glove-before-after.jpg"
echo "glove-before-after.jpg $(du -k "$OUT/glove-before-after.jpg" | cut -f1) KB"
