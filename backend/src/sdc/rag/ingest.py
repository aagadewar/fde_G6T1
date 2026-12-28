"""SOP ingestion into a Bedrock Knowledge Base (increment 2.3).

TODO(Sprint 2):
  1. Upload SOPs (Markdown/PDF from the data pack) to S3.
  2. Create the Knowledge Base + data source (console, CDK or boto3 `bedrock-agent`).
  3. Call `start_sync` below after every SOP change.
Keep chunking and metadata (document, section) so answers can cite them.
"""

import boto3

from sdc.config import get_settings


def start_sync(knowledge_base_id: str, data_source_id: str) -> str:
    client = boto3.client("bedrock-agent", region_name=get_settings().aws_region)
    resp = client.start_ingestion_job(
        knowledgeBaseId=knowledge_base_id, dataSourceId=data_source_id
    )
    return resp["ingestionJob"]["ingestionJobId"]
