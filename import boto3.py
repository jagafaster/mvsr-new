import boto3
import time
import os

s3 = boto3.client('s3')

def lambda_handler(event, context):

    print("Received event:", event)

    # Validate S3 event
    if 'Records' not in event:
        print("No S3 event found")
        return {
            'statusCode': 400,
            'body': 'Invalid event'
        }

    bucket_name = event['Records'][0]['s3']['bucket']['name']

    print(f"Bucket Name: {bucket_name}")

    # Wait 2 minutes
    time.sleep(120)

    # List bucket contents
    response = s3.list_objects_v2(Bucket=bucket_name)

    if 'Contents' not in response:
        print("Bucket empty")
        return

    objects = response['Contents']

    for obj in objects:

        key = obj['Key']

        print(f"Checking: {key}")

        # Skip already sorted files
        if '/' in key:
            continue

        # Only process txt files
        if not key.endswith('.txt'):
            continue

        filename = os.path.splitext(key)[0]

        # Ensure filename is numeric
        if not filename.isdigit():
            continue

        number = int(filename)

        # Calculate folder range
        start = ((number - 1) // 10) * 10 + 1
        end = start + 9

        folder_name = f"{start}-{end}"

        new_key = f"{folder_name}/{key}"

        print(f"Moving {key} -> {new_key}")

        # Copy object
        s3.copy_object(
            Bucket=bucket_name,
            CopySource={
                'Bucket': bucket_name,
                'Key': key
            },
            Key=new_key
        )

        # Delete original object
        s3.delete_object(
            Bucket=bucket_name,
            Key=key
        )

    return {
        'statusCode': 200,
        'body': 'Files sorted successfully'
    }
