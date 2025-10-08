# Example Run

This example demonstrates common operations.

```bash
# Inspect a photo
metapurge inspect photo.jpg

# Strip metadata (strict)
metapurge strip photo.jpg --preset=strict --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"

# Create encrypted backup
metapurge backup photo.jpg --encrypt --keyfile=/home/user/.config/metapurge/backup.key

# Notarize sanitized file
metapurge notarize photo.jpg.san --out photo_notarize.zip
```
