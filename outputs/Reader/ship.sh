set -eu
base=../../work/reader
for f in "$base"/"$1"-*.bin "$base"/upload.json reader.py
do
  colab upload -s readerft "$f" "/content/$(basename "$f")"
done
colab exec -s readerft -f launch_remote.py --timeout 150
