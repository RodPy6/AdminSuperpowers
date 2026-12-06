import config
import zipfile


def read_zip(file):
    with zipfile.ZipFile(file) as archive:
        names = [name for name in archive.namelist()]
    file.seek(0)

    for extension, operating_system in config.EXTENSION_TO_OS:
        if any(extension in name.lower() for name in names):
            return extension.rstrip("/"), operating_system
    return None, None