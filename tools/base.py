import oci
import os
from functools import lru_cache


@lru_cache(maxsize=1)
def get_config() -> dict:
    profile = os.getenv("OCI_CLI_PROFILE", "DEFAULT")
    config_file = os.path.expanduser(os.getenv("OCI_CLI_CONFIG_FILE", "~/.oci/config"))
    return oci.config.from_file(file_location=config_file, profile_name=profile)


def get_tenancy_id() -> str:
    return get_config()["tenancy"]


def make_identity_client() -> oci.identity.IdentityClient:
    return oci.identity.IdentityClient(get_config())


def make_compute_client() -> oci.core.ComputeClient:
    return oci.core.ComputeClient(get_config())


def make_network_client() -> oci.core.VirtualNetworkClient:
    return oci.core.VirtualNetworkClient(get_config())


def make_object_storage_client() -> oci.object_storage.ObjectStorageClient:
    return oci.object_storage.ObjectStorageClient(get_config())


def make_container_engine_client() -> oci.container_engine.ContainerEngineClient:
    return oci.container_engine.ContainerEngineClient(get_config())
