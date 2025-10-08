# MetaPurge-X 🛡️

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

**MetaPurge-X** is a secure, offline-first metadata inspector and sanitizer for Linux. It removes sensitive metadata (GPS coordinates, timestamps, device IDs, camera models) from images, PDFs, Office documents, and media files while maintaining data integrity through cryptographic auditing.

[![CI Status](https://github.com/Sud0-x/MetaPurge-X/actions/workflows/ci.yml/badge.svg)](https://github.com/Sud0-x/MetaPurge-X/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**MetaPurge-X** is a secure, offline-first metadata inspector and sanitizer for Linux. It removes sensitive metadata (GPS, timestamps, device IDs, camera models) from images, PDFs, Office documents, and media files while maintaining data integrity through cryptographic auditing.

## ⚠️ Ethical Use Only

**MetaPurge-X is designed for legitimate privacy protection and data sanitization.** 

- ✅ **Legitimate Use**: Remove metadata from your own files before sharing
- ✅ **Privacy Protection**: Sanitize files to protect personal information  
- ✅ **Compliance**: Meet data protection requirements
- ❌ **Prohibited**: Tampering with evidence, hiding malicious activity, unauthorized file modification

By using this tool, you agree to use it only for ethical purposes and with proper authorization.

## Features

- **Comprehensive Format Support**: JPEG, PNG, WEBP, HEIC, PDF, DOCX, ODT, MP3, MP4, MKV, and more
- **Selective Sanitization**: Choose which metadata fields to keep or remove
- **Encrypted Backups**: AES-256-GCM encryption with Argon2id key derivation
- **Audit Trail**: Cryptographically signed records of all operations
- **Offline-First**: No network dependencies, works completely offline
- **Consent Gates**: Explicit authorization required for destructive operations
- **Web UI**: Optional local web interface with drag-and-drop support
- **Forensic Mode**: Inspect-only mode that never modifies originals

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Sud0-x/MetaPurge-X.git
cd MetaPurge-X

# Install Python dependencies
pip install -r requirements.txt

# Install system dependencies (Ubuntu/Debian)
sudo apt update
sudo apt install -y exiftool ffmpeg

# Build the binary
make build
```

### Basic Usage

```bash
# Accept EULA (required on first run)
./dist/metapurge --help

# Inspect metadata
./dist/metapurge inspect photo.jpg

# Strip sensitive metadata (requires consent)
./dist/metapurge strip photo.jpg --preset=strict --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"

# Batch process directory
./dist/metapurge batch /path/to/photos --preset=balanced --confirm

# Start web UI
./dist/metapurge ui --port 8080
```

## Supported Formats

| Category | Formats | Metadata Types |
|----------|---------|----------------|
| **Images** | JPEG, PNG, WEBP, HEIC/HEIF, GIF | EXIF, IPTC, XMP, MakerNotes |
| **Documents** | PDF, DOCX, ODT | Document properties, XMP, embedded objects |
| **Audio** | MP3, WAV, FLAC, M4A | ID3 tags, format-specific metadata |
| **Video** | MP4, MKV, MOV, AVI | Container metadata, stream info |
| **Generic** | Any file | Via hachoir-metadata parser |

## Security Features

- **Consent Enforcement**: Destructive operations require explicit consent phrase
- **EULA Acceptance**: Required on first run with audit trail
- **Encrypted Backups**: Military-grade AES-256-GCM encryption
- **Audit Logging**: Every operation logged with HMAC signatures
- **Offline Operation**: No network dependencies or data leakage
- **Binary Integrity**: Third-party tools validated with SHA256 checksums

## Dependencies

MetaPurge-X requires these external tools:

- **exiftool**: For comprehensive EXIF/IPTC/XMP extraction
- **ffmpeg**: For audio/video metadata processing

See `third_party/README.md` for installation instructions and checksums.

## Documentation

- [Usage Guide](USAGE.md) - Detailed command reference
- [Security Model](SECURITY.md) - Threat model and cryptographic details  
- [Plugin Development](docs/PLUGIN.md) - Extending MetaPurge-X
- [Offline Maps](docs/OFFLINE_MAPS.md) - How to add local tile packs without CDNs
- [Example Run](EXAMPLE_RUN.md) - Step-by-step examples

## Development

```bash
# Install development dependencies
make install-dev

# Run tests
make test

# Lint code
make lint

# Build single binary
make build
```

## License

MIT License - see [LICENSE](LICENSE) file.

## Contributing

Contributions welcome! Please ensure all contributions maintain the ethical use focus and security-first design principles.

---

**Remember**: With great power comes great responsibility. Use MetaPurge-X ethically.