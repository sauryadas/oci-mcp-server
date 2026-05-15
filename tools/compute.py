import oci
from typing import Optional
from .base import make_compute_client


def register_tools(mcp) -> None:

    @mcp.tool()
    def list_instances(
        compartment_id: str,
        lifecycle_state: Optional[str] = None,
    ) -> str:
        """
        List compute instances in a compartment.
        lifecycle_state options: RUNNING, STOPPED, STARTING, STOPPING, TERMINATED, TERMINATING.
        Omit lifecycle_state to see all non-terminated instances.
        """
        client = make_compute_client()
        kwargs: dict = {}
        if lifecycle_state:
            kwargs["lifecycle_state"] = lifecycle_state.upper()
        instances = oci.pagination.list_call_get_all_results(
            client.list_instances, compartment_id, **kwargs
        ).data
        active = [i for i in instances if i.lifecycle_state != "TERMINATED"]
        if not active:
            return f"No instances found in compartment {compartment_id}."
        lines = [
            f"  {i.display_name}\n    Shape: {i.shape}  |  State: {i.lifecycle_state}  |  AD: {i.availability_domain}\n    OCID: {i.id}"
            for i in active
        ]
        return f"Instances ({len(active)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def get_instance(instance_id: str) -> str:
        """Get full details of a compute instance by its OCID."""
        client = make_compute_client()
        i = client.get_instance(instance_id).data
        shape_config = i.shape_config
        cpu = f"{shape_config.ocpus} OCPUs" if shape_config else "N/A"
        mem = f"{shape_config.memory_in_gbs} GB RAM" if shape_config else "N/A"
        return (
            f"Name:            {i.display_name}\n"
            f"OCID:            {i.id}\n"
            f"State:           {i.lifecycle_state}\n"
            f"Shape:           {i.shape}  ({cpu}, {mem})\n"
            f"Region:          {i.region}\n"
            f"AD:              {i.availability_domain}\n"
            f"Fault Domain:    {i.fault_domain}\n"
            f"Image:           {i.image_id}\n"
            f"Created:         {i.time_created}"
        )

    @mcp.tool()
    def list_shapes(compartment_id: str) -> str:
        """List compute shapes available in a compartment, grouped by family."""
        client = make_compute_client()
        shapes = oci.pagination.list_call_get_all_results(
            client.list_shapes, compartment_id
        ).data
        by_family: dict[str, list[str]] = {}
        for s in shapes:
            family = s.shape.split(".")[0]
            by_family.setdefault(family, []).append(s.shape)
        lines = []
        for family in sorted(by_family):
            lines.append(f"  {family}:")
            for shape in sorted(set(by_family[family])):
                lines.append(f"    - {shape}")
        return "Available shapes:\n" + "\n".join(lines)
