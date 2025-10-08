# Third-party Binaries: ffmpeg and exiftool

MetaPurge-X requires local binaries for ffmpeg and exiftool. The project does NOT auto-download them. You must place static binaries and provide their SHA256 checksums for validation.

Paths expected by build and runtime:
- /opt/metapurge/bin/ffmpeg
- /opt/metapurge/bin/exiftool

Validation:
- Provide a checksums file: third_party/checksums.txt
- Format:
  sha256sum  /opt/metapurge/bin/ffmpeg
  sha256sum  /opt/metapurge/bin/exiftool

Example (replace with real checksums from your offline artifacts):
- 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef  /opt/metapurge/bin/ffmpeg
- abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789  /opt/metapurge/bin/exiftool

Recommended static builds (choose one appropriate for your CPU/OS):

ffmpeg (static Linux x86_64):
- URL: https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz
- After extracting, copy ./ffmpeg to /opt/metapurge/bin/ffmpeg and ./ffprobe to /opt/metapurge/bin/ffprobe (optional).

exiftool (Linux):
- URL: https://exiftool.org/Image-ExifTool-12.76.tar.gz (or newer)
- Build or install the "exiftool" script and dependencies, then copy the executable wrapper to /opt/metapurge/bin/exiftool.

Offline installation steps:
1) Transfer binaries via USB or other offline medium
2) Place at /opt/metapurge/bin and chmod +x
3) Compute checksums: sha256sum /opt/metapurge/bin/ffmpeg /opt/metapurge/bin/exiftool > third_party/checksums.txt
4) The build script validates these checksums before bundling

Alternatively, run the helper:

```bash
bash scripts/update_checksums.sh
```

Note:
- You may also rely on system PATH binaries. The build script will use /opt/metapurge/bin preferentially, else fallback to PATH.
- If you cannot provide exact checksums here, the build will still proceed but warn you; however, for production use you MUST validate checksums offline.
