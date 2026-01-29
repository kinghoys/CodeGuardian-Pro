# GitHub App Configuration Guide

## Step 1: Create GitHub App

1. Go to: https://github.com/settings/apps/new
2. Fill in:
   - **GitHub App name**: CodeGuardian Pro
   - **Homepage URL**: https://github.com/yourusername/codeguardian
   - **Webhook URL**: `https://your-domain.com/github/webhook` (use ngrok for testing)
   - **Webhook secret**: Generate a random string (save in .env)

## Step 2: Permissions

Set these permissions:
- **Pull requests**: Read & write
- **Checks**: Read & write  
- **Contents**: Read-only
- **Metadata**: Read-only

## Step 3: Subscribe to Events

Enable:
- [x] Pull request

## Step 4: Generate Private Key

1. Scroll to bottom of app settings
2. Click "Generate a private key"
3. Save the `.pem` file to project root
4. Note the App ID

## Step 5: Install App

1. Click "Install App" (left sidebar)
2. Select repositories to enable
3. Note the Installation ID from URL

## Step 6: Configure .env

```bash
# GitHub Integration
GITHUB_APP_ID=123456
GITHUB_PRIVATE_KEY_PATH=./codeguardian-pro.pem
GITHUB_WEBHOOK_SECRET=your-random-secret-here
API_PORT=8000
```

## Step 7: Local Testing with ngrok

```bash
# Install ngrok
# Download from https://ngrok.com/download

# Start API server
python api_server.py

# In another terminal, expose localhost
ngrok http 8000

# Copy the https URL (e.g., https://abc123.ngrok.io)
# Update GitHub App webhook URL to: https://abc123.ngrok.io/github/webhook
```

## Step 8: Test

1. Create a test PR in an installed repository
2. Check API logs for webhook received
3. Verify comment appears on PR
4. Check commit status updated

## Production Deployment

### Option 1: Cloud VM (DigitalOcean, AWS)

```bash
# SSH into server
ssh user@your-server.com

# Clone repository
git clone https://github.com/yourusername/codeguardian.git
cd codeguardian

# Install
pip install -r requirements.txt
pip install -r requirements-github.txt
pip install -r requirements-api.txt

# Set up .env
nano .env  # Add your keys

# Install PM2 (process manager)
npm install -g pm2

# Start API
pm2 start api_server.py --interpreter python3 --name codeguardian-api

# Enable startup
pm2 startup
pm2 save
```

### Option 2: Docker

```bash
docker build -t codeguardian-api .
docker run -d -p 8000:8000 --env-file .env codeguardian-api
```

## Troubleshooting

### Webhook not received
- Check GitHub App webhook URL is correct
- Verify webhook secret matches .env
- Check firewall allows port 8000
- Review GitHub delivery logs

### Authentication errors
- Verify App ID is correct
- Check private key file path
- Ensure installation ID is valid

### Comments not posting
- Check "Pull requests: Write" permission
- Verify installation has access to repository
- Review API logs for errors
