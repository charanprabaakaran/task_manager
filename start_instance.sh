#!/bin/bash
INSTANCE_ID="i-073f65d7289e21200"
REGION="us-east-1"

aws ec2 start-instances --instance-ids $INSTANCE_ID --region $REGION
aws ec2 wait instance-running --instance-ids $INSTANCE_ID --region $REGION
echo "Instance Running"

IP=$(aws ec2 describe-instances \
  --instance-ids $INSTANCE_ID \
  --region $REGION \
  --query "Reservations[].Instances[].PublicIpAddress" \
  --output text)

echo "connecting to $IP"

ssh -i "/c/Users/Charan/Desktop/ce/Key pairs/demo_vpc_ec2.pem" ec2-user@$IP
