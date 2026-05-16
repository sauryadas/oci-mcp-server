import oci
from typing import Optional
from .base import make_container_engine_client


def _node_count(np) -> str:
    """Return the configured size of a node pool, handling both modern and legacy configs."""
    details = getattr(np, "node_config_details", None)
    if details is not None and getattr(details, "size", None) is not None:
        return str(details.size)
    qps = getattr(np, "quantity_per_subnet", None)
    subnet_ids = getattr(np, "subnet_ids", None)
    if qps and subnet_ids:
        return str(qps * len(subnet_ids))
    return "N/A"


def register_tools(mcp) -> None:

    @mcp.tool()
    def list_oke_clusters(compartment_id: str) -> str:
        """List Oracle Container Engine for Kubernetes (OKE) clusters in a compartment."""
        client = make_container_engine_client()
        clusters = oci.pagination.list_call_get_all_results(
            client.list_clusters, compartment_id
        ).data
        active = [c for c in clusters if c.lifecycle_state not in ("DELETED", "DELETING")]
        if not active:
            return f"No OKE clusters found in compartment {compartment_id}."
        lines = [
            f"  {c.name}\n    K8s: {c.kubernetes_version}  |  State: {c.lifecycle_state}\n    OCID: {c.id}"
            for c in active
        ]
        return f"OKE Clusters ({len(active)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def get_oke_cluster(cluster_id: str) -> str:
        """Get full details for an OKE cluster including endpoint config, add-ons, and node pool summary."""
        client = make_container_engine_client()
        c = client.get_cluster(cluster_id).data
        node_pools = oci.pagination.list_call_get_all_results(
            client.list_node_pools,
            c.compartment_id,
            cluster_id=cluster_id,
        ).data

        ep = c.endpoints
        endpoint_str = ep.public_endpoint or ep.private_endpoint or "Not configured"

        result = (
            f"Name:         {c.name}\n"
            f"OCID:         {c.id}\n"
            f"State:        {c.lifecycle_state}\n"
            f"K8s Version:  {c.kubernetes_version}\n"
            f"VCN:          {c.vcn_id}\n"
            f"Endpoint:     {endpoint_str}\n"
            f"Created:      {c.metadata.time_created if c.metadata else 'N/A'}\n"
            f"Node Pools:   {len(node_pools)}"
        )

        if node_pools:
            result += "\n\nNode Pools:"
            for np in node_pools:
                result += (
                    f"\n  - {np.name}"
                    f"\n      Shape: {np.node_shape}  |  K8s: {np.kubernetes_version}  |  Nodes: {_node_count(np)}"
                    f"\n      OCID: {np.id}"
                )
        return result

    @mcp.tool()
    def list_node_pools(
        compartment_id: str,
        cluster_id: Optional[str] = None,
    ) -> str:
        """
        List OKE node pools in a compartment.
        Optionally scope to a specific cluster with cluster_id.
        """
        client = make_container_engine_client()
        kwargs: dict = {}
        if cluster_id:
            kwargs["cluster_id"] = cluster_id
        pools = oci.pagination.list_call_get_all_results(
            client.list_node_pools, compartment_id, **kwargs
        ).data
        active = [p for p in pools if p.lifecycle_state not in ("DELETED", "DELETING")]
        if not active:
            return "No node pools found."
        lines = [
            f"  {p.name}\n    Shape: {p.node_shape}  |  K8s: {p.kubernetes_version}  |  Nodes: {_node_count(p)}  |  State: {p.lifecycle_state}\n    OCID: {p.id}"
            for p in active
        ]
        return f"Node Pools ({len(active)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_cluster_options(compartment_id: str) -> str:
        """List Kubernetes versions and shapes available for new OKE clusters in a compartment."""
        client = make_container_engine_client()
        opts = client.get_cluster_options("all").data
        versions = "\n".join(f"  - {v}" for v in (opts.kubernetes_versions or []))
        return f"Supported Kubernetes versions:\n{versions}"
