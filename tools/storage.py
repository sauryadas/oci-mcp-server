import oci
from typing import Optional
from .base import make_object_storage_client


def register_tools(mcp) -> None:

    @mcp.tool()
    def get_object_storage_namespace() -> str:
        """Get the Object Storage namespace for this tenancy. Required for bucket operations."""
        client = make_object_storage_client()
        ns = client.get_namespace().data
        return f"Object Storage namespace: {ns}"

    @mcp.tool()
    def list_buckets(compartment_id: str) -> str:
        """List Object Storage buckets in a compartment."""
        client = make_object_storage_client()
        ns = client.get_namespace().data
        buckets = oci.pagination.list_call_get_all_results(
            client.list_buckets, ns, compartment_id
        ).data
        if not buckets:
            return f"No buckets found in compartment {compartment_id}."
        lines = [
            f"  {b.name}\n    Created: {b.time_created}"
            for b in buckets
        ]
        return f"Buckets (namespace: {ns}, count: {len(buckets)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_objects(
        bucket_name: str,
        prefix: Optional[str] = None,
        limit: int = 50,
    ) -> str:
        """
        List objects in an Object Storage bucket.
        Use prefix to filter by path prefix. limit caps results (default 50, max 1000).
        """
        client = make_object_storage_client()
        ns = client.get_namespace().data
        kwargs: dict = {"limit": min(limit, 1000)}
        if prefix:
            kwargs["prefix"] = prefix
        resp = client.list_objects(ns, bucket_name, **kwargs).data
        if not resp.objects:
            return f"No objects found in bucket '{bucket_name}'" + (f" with prefix '{prefix}'" if prefix else "") + "."
        lines = [
            f"  {o.name}  |  {o.size:,} bytes  |  {o.time_modified}"
            for o in resp.objects
        ]
        result = f"Objects in '{bucket_name}' ({len(resp.objects)} shown):\n\n" + "\n".join(lines)
        if resp.next_start_with:
            result += f"\n\n(Truncated — use prefix='{resp.next_start_with}' to page forward)"
        return result

    @mcp.tool()
    def get_bucket(bucket_name: str, compartment_id: Optional[str] = None) -> str:
        """Get metadata for a specific bucket: storage tier, versioning, replication, access type."""
        client = make_object_storage_client()
        ns = client.get_namespace().data
        kwargs: dict = {}
        if compartment_id:
            kwargs["namespace_name"] = ns
        b = client.get_bucket(ns, bucket_name).data
        return (
            f"Bucket:        {b.name}\n"
            f"Namespace:     {b.namespace}\n"
            f"Storage Tier:  {b.storage_tier}\n"
            f"Versioning:    {b.versioning}\n"
            f"Public Access: {b.public_access_type}\n"
            f"Replication:   {'Enabled' if b.replication_enabled else 'Disabled'}\n"
            f"Created:       {b.time_created}\n"
            f"OCID:          {b.id}"
        )
