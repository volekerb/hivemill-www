# Product screenshots

Current web console screenshots are captured through the browser at 1920×1080 from the release-pinned native demo. Rebuild with:

```
python3 tools/refresh_marketing_captures.py --factory /path/to/clean/release-checkout
```

The source images are real console captures with fictional fixture data. Full-HD browser originals are in `assets/brand/captures/native-v060/`. The builder retains the complete viewport: 2x is 1920×1080 and 1x is downsampled to 960×540. It emits PNG and lossless WebP. It records the renderer source, release commit, capture path, byte hash and dimensions in `assets/img/SOURCES.json`. It never uses the retired Python demo captures. The source checkout must match the release pin.

The 28-second social and website tour is composed from these full-HD captures, with Instrument Sans typography, animated workflow markers, eased headline reveals and moving UI close-ups. MP4 is H.264 at 30 fps; GIF is 15 fps. Fictional data is explicitly labeled. No interface values or controls are drawn into the screenshots. Historical Herdr desktop panels remain catalog references and are labeled as such. Product figures support light/dark appearance and full-density inspection.
