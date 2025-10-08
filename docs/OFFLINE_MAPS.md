# Offline Maps (Leaflet) — Local Tile Packs

MetaPurge-X is offline-first and does not use any CDNs. If you want to display maps in a future UI module (e.g., to visualize GPS points) you must provide local tiles.

This repository does not enable maps by default. If you choose to add them:

1) Prepare a local tile pack
- Use MBTiles or a folder of XYZ tiles (e.g., ./tiles/{z}/{x}/{y}.png)
- Ensure the tiles are bundled locally or mounted read-only

2) Serve tiles locally
- Add a Flask route to serve from a local directory, for example:
  GET /tiles/<z>/<x>/<y>.png -> reads from ./tiles/z/x/y.png

3) Leaflet initialization (no CDN)
- Vendor Leaflet JS/CSS locally in src/metapurge/ui/static/vendor/leaflet/
- Example:

```html
<link rel="stylesheet" href="/static/vendor/leaflet/leaflet.css" />
<script src="/static/vendor/leaflet/leaflet.js"></script>
<div id="map" style="height: 300px;"></div>
<script>
const map = L.map('map').setView([0,0], 2);
L.tileLayer('/tiles/{z}/{x}/{y}.png', { maxZoom: 18 }).addTo(map);
</script>
```

4) Security considerations
- Do not load remote tiles or use any remote APIs
- Keep token protection for any endpoints you add

5) Packaging
- Include the tile pack in PyInstaller via --add-data, or document how to mount it at runtime
