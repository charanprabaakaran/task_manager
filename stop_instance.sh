#!/bin/bash
INSTANCE_ID="i-073f65d7289e21200"
REGION="us-east-1"

echo "Stopping instance..."

aws ec2 stop-instances --instance-ids $INSTANCE_ID --region $REGION

aws ec2 wait instance-stopped --instance-ids $INSTANCE_ID --region $REGION

echo "Instance Stopped"
