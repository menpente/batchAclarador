#!/bin/bash
# Quick script to create .env file from template

echo "Creating .env file from template..."
cp .env.template .env

echo ""
echo "✅ Created .env file!"
echo ""
echo "Now edit .env and fill in your credentials:"
echo "  nano .env"
echo "  # or"
echo "  code .env"
echo ""
echo "Replace the placeholder values with your actual:"
echo "  - GOOGLE_CLIENT_ID"
echo "  - GOOGLE_CLIENT_SECRET"
echo "  - GROQ_API_KEY (optional)"
