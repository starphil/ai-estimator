aws iam simulate-principal-policy \
    --policy-source-arn arn:aws:iam::054663422011:user/AlexeyF \
    --action-names bedrock:InvokeModel \
    --resource-arns arn:aws:bedrock:eu-west-2::foundation-model/amazon.titan-image-generator-v1