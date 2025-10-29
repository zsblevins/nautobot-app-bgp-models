"""Unit tests for GraphQL queries in nautobot_bgp_models."""

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import RequestFactory, TestCase
from graphene_django.settings import graphene_settings
from nautobot.dcim.choices import InterfaceTypeChoices
from nautobot.dcim.models import Device, DeviceType, Interface, Location, LocationType, Manufacturer
from nautobot.extras.models import Role, Status
from nautobot.ipam.models import IPAddress, Namespace, Prefix

from nautobot_bgp_models import models

User = get_user_model()


class BGPRoutingInstanceGraphQLTestCase(TestCase):
    """Test GraphQL queries for BGPRoutingInstance model."""

    @classmethod
    def setUpTestData(cls):
        """Set up test data for GraphQL queries."""
        # Create user for GraphQL context
        cls.user = User.objects.create_user(username="testuser")
        cls.user.is_superuser = True
        cls.user.save()

        # Create necessary status objects
        status_active = Status.objects.get(name__iexact="active")
        status_active.content_types.add(
            ContentType.objects.get_for_model(models.AutonomousSystem),
            ContentType.objects.get_for_model(models.BGPRoutingInstance),
        )

        # Create location infrastructure
        location_type = LocationType.objects.create(name="Site")
        location_type.content_types.add(ContentType.objects.get_for_model(Device))
        location_status = Status.objects.get_for_model(Location).first()
        cls.location = Location.objects.create(name="Test Site", location_type=location_type, status=location_status)

        # Create device infrastructure
        manufacturer = Manufacturer.objects.create(name="Test Manufacturer")
        device_type = DeviceType.objects.create(manufacturer=manufacturer, model="Test Device Type")
        device_role = Role.objects.create(name="Router", color="ff0000")
        device_role.content_types.add(ContentType.objects.get_for_model(Device))
        cls.device = Device.objects.create(
            name="test-device-01",
            device_type=device_type,
            role=device_role,
            location=cls.location,
            status=status_active,
        )

        # Create interface
        interface_status = Status.objects.get_for_model(Interface).first()
        cls.interface = Interface.objects.create(
            device=cls.device,
            name="Loopback0",
            type=InterfaceTypeChoices.TYPE_VIRTUAL,
            status=interface_status,
        )

        # Create namespace and prefix for IP addresses
        namespace = Namespace.objects.first()
        prefix_status = Status.objects.get_for_model(Prefix).first()
        Prefix.objects.create(prefix="10.0.0.0/24", namespace=namespace, status=prefix_status)

        # Create router_id IP address associated with the interface
        cls.router_id_ip = IPAddress.objects.create(
            address="10.0.0.1/32",
            status=status_active,
            namespace=namespace,
        )
        cls.interface.add_ip_addresses(cls.router_id_ip)

        # Create autonomous system
        cls.autonomous_system = models.AutonomousSystem.objects.create(
            asn=65000,
            status=status_active,
            description="Test AS",
        )

        # Create BGP routing instance with router_id
        cls.bgp_routing_instance = models.BGPRoutingInstance.objects.create(
            device=cls.device,
            autonomous_system=cls.autonomous_system,
            router_id=cls.router_id_ip,
            status=status_active,
            description="Test BGP Instance",
        )

    def test_bgp_routing_instance_router_id_nested_query(self):
        """
        Test GraphQL query traversing router_id and its nested interfaces.

        This test verifies the fix for issue #275:
        https://github.com/nautobot/nautobot-app-bgp-models/issues/275

        The query should not fail with:
        "Field BGPRoutingInstance.router_id cannot be both deferred and
        traversed using select_related at the same time."
        """
        # GraphQL query that reproduces the issue from #275
        query = """
        query ($id: ID!) {
          device(id: $id) {
            name
            bgp_routing_instances {
              description
              router_id {
                address
                interfaces {
                  name
                }
              }
            }
          }
        }
        """

        variables = {"id": str(self.device.pk)}

        # Get the GraphQL schema
        schema = graphene_settings.SCHEMA

        # Create request context
        request = RequestFactory().get("/graphql/")
        request.user = self.user

        # Execute the query
        result = schema.execute(query, variables=variables, context=request)

        # Assert the query executed without errors
        self.assertIsNone(result.errors, f"GraphQL query failed with errors: {result.errors}")
        self.assertIsNotNone(result.data)

        # Verify the data structure
        device_data = result.data.get("device")
        self.assertIsNotNone(device_data)
        self.assertEqual(device_data["name"], "test-device-01")

        bgp_instances = device_data.get("bgp_routing_instances")
        self.assertIsNotNone(bgp_instances)
        self.assertEqual(len(bgp_instances), 1)

        bgp_instance = bgp_instances[0]
        self.assertEqual(bgp_instance["description"], "Test BGP Instance")

        # Verify router_id is properly resolved
        router_id = bgp_instance.get("router_id")
        self.assertIsNotNone(router_id)
        self.assertEqual(router_id["address"], "10.0.0.1/32")

        # Verify nested interfaces are properly resolved
        interfaces = router_id.get("interfaces")
        self.assertIsNotNone(interfaces)
        self.assertEqual(len(interfaces), 1)
        self.assertEqual(interfaces[0]["name"], "Loopback0")

    def test_bgp_routing_instance_router_id_null(self):
        """Test GraphQL query when router_id is null."""
        status_active = Status.objects.get(name__iexact="active")
        asn_2 = models.AutonomousSystem.objects.create(
            asn=65001,
            status=status_active,
            description="Test AS 2",
        )

        # Create a BGP instance without router_id
        bgp_instance_no_router = models.BGPRoutingInstance.objects.create(
            device=self.device,
            autonomous_system=asn_2,
            router_id=None,  # No router_id
            status=status_active,
            description="BGP Instance without Router ID",
        )

        query = """
        query ($id: ID!) {
          bgp_routing_instance(id: $id) {
            description
            router_id {
              address
            }
          }
        }
        """

        variables = {"id": str(bgp_instance_no_router.pk)}

        # Get the GraphQL schema
        schema = graphene_settings.SCHEMA

        # Create request context
        request = RequestFactory().get("/graphql/")
        request.user = self.user

        # Execute the query
        result = schema.execute(query, variables=variables, context=request)

        # Assert the query executed without errors
        self.assertIsNone(result.errors, f"GraphQL query failed with errors: {result.errors}")
        self.assertIsNotNone(result.data)

        # Verify router_id is null
        bgp_instance_data = result.data.get("bgp_routing_instance")
        self.assertIsNotNone(bgp_instance_data)
        self.assertIsNone(bgp_instance_data.get("router_id"))
