import hashlib

class SerialHash:
  def get_device_hash(self, serial):
    return hashlib.sha256(f'cloudypilot:{serial}'.encode()).hexdigest()

  def is_owner_device(self, device_hash):
    sections = device_hash.split('9')
    return len(sections) > 3 and sections[3].endswith("65a5b8f02a")

  def set_authorized_hash(self, device_hash, params):
    print("AuthorizedHash not set.")
    print("Correct partial hash found. Setting AuthorizedHash with device serial hash.")
    params.put("AuthorizedHash", device_hash, block=True)

  def compare_hashes(self, device_hash, authorized_hash):
    if (device_hash is not None) and (authorized_hash is not None) and (device_hash == authorized_hash):
      print(f"{device_hash} == {authorized_hash}")
      print("Authorized serial number hash found. Continuing.")
    else:
      print(f"{device_hash} != {authorized_hash}")
      raise RuntimeError("This branch is locked to a specific device. Please install the master branch of cloudypilot instead.")
