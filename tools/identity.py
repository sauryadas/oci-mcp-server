import oci
from typing import Optional
from .base import make_identity_client, get_tenancy_id, get_config


def register_tools(mcp) -> None:

    @mcp.tool()
    def get_tenancy() -> str:
        """Get details about the OCI tenancy: name, OCID, home region, and description."""
        config = get_config()
        client = make_identity_client()
        t = client.get_tenancy(config["tenancy"]).data
        return (
            f"Name:        {t.name}\n"
            f"OCID:        {t.id}\n"
            f"Home Region: {t.home_region_key}\n"
            f"Description: {t.description or 'N/A'}"
        )

    @mcp.tool()
    def list_compartments(parent_compartment_id: Optional[str] = None) -> str:
        """List active OCI compartments. Defaults to top-level compartments under the root tenancy."""
        client = make_identity_client()
        parent = parent_compartment_id or get_tenancy_id()
        compartments = oci.pagination.list_call_get_all_results(
            client.list_compartments,
            parent,
            lifecycle_state="ACTIVE",
        ).data
        if not compartments:
            return f"No active compartments found under {parent}."
        lines = [f"  {c.name}\n    OCID: {c.id}\n    Description: {c.description or 'N/A'}" for c in compartments]
        return f"Compartments under {parent}:\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_regions() -> str:
        """List all OCI regions the tenancy is subscribed to, marking the home region."""
        client = make_identity_client()
        regions = client.list_region_subscriptions(get_tenancy_id()).data
        lines = [
            f"  {r.region_name} {'(home)' if r.is_home_region else ''}"
            for r in sorted(regions, key=lambda r: r.region_name)
        ]
        return "Subscribed regions:\n" + "\n".join(lines)

    @mcp.tool()
    def list_availability_domains(compartment_id: Optional[str] = None) -> str:
        """List availability domains in a compartment (defaults to root tenancy)."""
        client = make_identity_client()
        cid = compartment_id or get_tenancy_id()
        ads = client.list_availability_domains(cid).data
        lines = [f"  {ad.name}" for ad in ads]
        return "Availability Domains:\n" + "\n".join(lines)
