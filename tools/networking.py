import oci
from typing import Optional
from .base import make_network_client


def register_tools(mcp) -> None:

    @mcp.tool()
    def list_vcns(compartment_id: str) -> str:
        """List Virtual Cloud Networks (VCNs) in a compartment."""
        client = make_network_client()
        vcns = oci.pagination.list_call_get_all_results(
            client.list_vcns,
            compartment_id,
            lifecycle_state="AVAILABLE",
        ).data
        if not vcns:
            return f"No VCNs found in compartment {compartment_id}."
        lines = [
            f"  {v.display_name}\n    CIDR: {v.cidr_block}  |  DNS: {v.dns_label or 'N/A'}\n    OCID: {v.id}"
            for v in vcns
        ]
        return f"VCNs ({len(vcns)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_subnets(compartment_id: str, vcn_id: Optional[str] = None) -> str:
        """
        List subnets in a compartment.
        Optionally filter by vcn_id to scope results to a single VCN.
        """
        client = make_network_client()
        kwargs: dict = {}
        if vcn_id:
            kwargs["vcn_id"] = vcn_id
        subnets = oci.pagination.list_call_get_all_results(
            client.list_subnets, compartment_id, **kwargs
        ).data
        if not subnets:
            return "No subnets found."
        lines = [
            f"  {s.display_name}\n    CIDR: {s.cidr_block}  |  AD: {s.availability_domain or 'Regional'}  |  {'Private' if s.prohibit_public_ip_on_vnic else 'Public'}\n    OCID: {s.id}"
            for s in subnets
        ]
        return f"Subnets ({len(subnets)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_security_lists(compartment_id: str, vcn_id: str) -> str:
        """List security lists for a given VCN, showing ingress/egress rule counts."""
        client = make_network_client()
        sls = oci.pagination.list_call_get_all_results(
            client.list_security_lists, compartment_id, vcn_id
        ).data
        if not sls:
            return "No security lists found."
        lines = [
            f"  {sl.display_name}\n    Ingress rules: {len(sl.ingress_security_rules)}  |  Egress rules: {len(sl.egress_security_rules)}\n    OCID: {sl.id}"
            for sl in sls
        ]
        return f"Security Lists ({len(sls)}):\n\n" + "\n\n".join(lines)

    @mcp.tool()
    def list_internet_gateways(compartment_id: str, vcn_id: str) -> str:
        """List internet gateways attached to a VCN."""
        client = make_network_client()
        igws = oci.pagination.list_call_get_all_results(
            client.list_internet_gateways, compartment_id, vcn_id
        ).data
        if not igws:
            return "No internet gateways found."
        lines = [
            f"  {g.display_name}  |  Enabled: {g.is_enabled}  |  State: {g.lifecycle_state}\n    OCID: {g.id}"
            for g in igws
        ]
        return f"Internet Gateways ({len(igws)}):\n\n" + "\n\n".join(lines)
