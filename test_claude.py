import boto3
import json

client = boto3.client("bedrock-runtime", region_name="eu-north-1")

prompt = "Explain Artificial Intelligence in simple words."

body = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 200,
    "messages": [
        {
            "role": "user",
            "content": prompt
        }
    ]
}

response = client.invoke_model(
    modelId="arn:aws:bedrock:eu-north-1:697683660741:application-inference-profile/mk7akywkpllc",
    body=json.dumps(body),
    contentType="application/json"
)

result = json.loads(response["body"].read())

print(result)