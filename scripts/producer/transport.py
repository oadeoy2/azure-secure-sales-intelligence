"""Explicit identity selection and unbuffered Event Hubs SDK construction.

Constructors are lazy: importing this module performs no authentication or I/O.
"""

from dataclasses import dataclass
import base64
import json
import re
from uuid import UUID


@dataclass(frozen=True)
class Connection:
    namespace: str
    hub: str
    credential_mode: str
    client_id: str = ""
    tenant_id: str = ""
    subscription_id: str = ""
    expected_principal_id: str = ""

    def validate(self):
        if str(UUID(self.expected_principal_id)) != self.expected_principal_id:
            raise ValueError("explicit expected principal object ID required")
        if not re.fullmatch(r"[a-z][a-z0-9-]{4,48}[a-z0-9]\.servicebus\.windows\.net", self.namespace):
            raise ValueError("invalid namespace hostname")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,49}", self.hub):
            raise ValueError("invalid hub name")
        if self.credential_mode == "managed-identity":
            if str(UUID(self.client_id)) != self.client_id or self.tenant_id or self.subscription_id:
                raise ValueError("managed identity requires only explicit canonical client_id")
        elif self.credential_mode == "azure-cli":
            if (self.client_id or str(UUID(self.tenant_id)) != self.tenant_id
                    or str(UUID(self.subscription_id)) != self.subscription_id):
                raise ValueError("CLI mode requires explicit tenant and subscription IDs")
        else:
            raise ValueError("select managed-identity or azure-cli explicitly")


class PrincipalCheckedCredential:
    """Check the SDK-issued token context without logging or persisting tokens.

    This is a local context guard, not signature verification or RBAC proof.
    Authentication/token validation at Event Hubs remains the service's job.
    """

    def __init__(self, credential, connection):
        self.credential, self.connection = credential, connection

    def get_token(self, *scopes, **kwargs):
        token = self.credential.get_token(*scopes, **kwargs)
        try:
            encoded = token.token.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
            if claims.get("oid") != self.connection.expected_principal_id:
                raise ValueError("wrong token principal")
            if self.connection.tenant_id and claims.get("tid") != self.connection.tenant_id:
                raise ValueError("wrong token tenant")
        except Exception:
            raise ValueError("token context does not match explicitly selected principal") from None
        return token

    def close(self):
        self.credential.close()


def create_checked_credential(connection, timeout):
    connection.validate()
    from azure.identity import AzureCliCredential, ManagedIdentityCredential
    if connection.credential_mode == "managed-identity":
        credential = ManagedIdentityCredential(client_id=connection.client_id,
                                               connection_timeout=timeout, read_timeout=timeout,
                                               retry_total=0)
    else:
        credential = AzureCliCredential(tenant_id=connection.tenant_id,
                                        subscription=connection.subscription_id,
                                        process_timeout=timeout)
    return PrincipalCheckedCredential(credential, connection)


def create_sdk_client(connection, timeout):
    from azure.eventhub import EventHubProducerClient
    credential = create_checked_credential(connection, timeout)
    try:
        client = EventHubProducerClient(
            connection.namespace, eventhub_name=connection.hub, credential=credential,
            buffered_mode=False, retry_total=0, logging_enable=False,
            auth_timeout=timeout, socket_timeout=min(timeout, 1),
        )
    except BaseException:
        credential.close()
        raise
    return client, credential


def sdk_event(event, body):
    from azure.eventhub import EventData
    result = EventData(body)
    result.properties = {"event_id": event["event_id"], "producer_run_id": event["producer_run_id"]}
    return result
