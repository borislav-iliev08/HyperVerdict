from pathlib import PurePosixPath

from cloudinary_storage.storage import MediaCloudinaryStorage


class ProofOfEducationCloudinaryStorage(MediaCloudinaryStorage):
    """Store previewable images as Cloudinary images and documents as raw files."""

    RAW_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png'}

    def _save(self, name, content):
        normalized_name = self._normalise_name(name)
        extension = PurePosixPath(normalized_name).suffix.lower()
        if extension in {'.jpg', '.jpeg', '.png'}:
            # Cloudinary image public IDs are extensionless. Removing the suffix
            # before upload ensures the storage routes it to the image resource type.
            normalized_name = normalized_name[:-len(extension)]
        return super()._save(normalized_name, content)

    def _get_resource_type(self, name):
        # Existing raw uploads retain their extension in Cloudinary's public ID.
        # New image uploads have extensionless image public IDs; PDFs retain theirs.
        if PurePosixPath(name).suffix.lower() in self.RAW_EXTENSIONS:
            return 'raw'
        return 'image'
