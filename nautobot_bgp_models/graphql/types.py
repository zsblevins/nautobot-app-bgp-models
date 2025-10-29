"""Custom GraphQL types for nautobot_bgp_models."""

from nautobot.core.graphql.types import OptimizedNautobotObjectType

from nautobot_bgp_models import models


class AutonomousSystemType(OptimizedNautobotObjectType):
    """Custom GraphQL type for AutonomousSystem model."""

    class Meta:
        model = models.AutonomousSystem
        fields = "__all__"


class AutonomousSystemRangeType(OptimizedNautobotObjectType):
    """Custom GraphQL type for AutonomousSystemRange model."""

    class Meta:
        model = models.AutonomousSystemRange
        fields = "__all__"


class BGPRoutingInstanceType(OptimizedNautobotObjectType):
    """Custom GraphQL type for BGPRoutingInstance model."""

    class Meta:
        model = models.BGPRoutingInstance
        fields = "__all__"


class PeerGroupTemplateType(OptimizedNautobotObjectType):
    """Custom GraphQL type for PeerGroupTemplate model."""

    class Meta:
        model = models.PeerGroupTemplate
        fields = "__all__"


class PeerGroupType(OptimizedNautobotObjectType):
    """Custom GraphQL type for PeerGroup model."""

    class Meta:
        model = models.PeerGroup
        fields = "__all__"


class PeerEndpointType(OptimizedNautobotObjectType):
    """Custom GraphQL type for PeerEndpoint model."""

    class Meta:
        model = models.PeerEndpoint
        fields = "__all__"


class PeeringType(OptimizedNautobotObjectType):
    """Custom GraphQL type for Peering model."""

    class Meta:
        model = models.Peering
        fields = "__all__"


class AddressFamilyType(OptimizedNautobotObjectType):
    """Custom GraphQL type for AddressFamily model."""

    class Meta:
        model = models.AddressFamily
        fields = "__all__"


class PeerGroupAddressFamilyType(OptimizedNautobotObjectType):
    """Custom GraphQL type for PeerGroupAddressFamily model."""

    class Meta:
        model = models.PeerGroupAddressFamily
        fields = "__all__"


class PeerEndpointAddressFamilyType(OptimizedNautobotObjectType):
    """Custom GraphQL type for PeerEndpointAddressFamily model."""

    class Meta:
        model = models.PeerEndpointAddressFamily
        fields = "__all__"


# Register all custom GraphQL types
graphql_types = [
    AutonomousSystemType,
    AutonomousSystemRangeType,
    BGPRoutingInstanceType,
    PeerGroupTemplateType,
    PeerGroupType,
    PeerEndpointType,
    PeeringType,
    AddressFamilyType,
    PeerGroupAddressFamilyType,
    PeerEndpointAddressFamilyType,
]
