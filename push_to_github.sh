#!/bin/bash

echo "========================================="
echo "   SmartBus - Push to GitHub Script"
echo "========================================="
echo ""
echo "This script will help you push the SmartBus project to GitHub."
echo ""
echo "Choose an authentication method:"
echo "1) Use Personal Access Token (Recommended)"
echo "2) Use GitHub CLI (gh auth login)"
echo "3) Exit"
echo ""
read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "To create a Personal Access Token:"
        echo "1. Go to: https://github.com/settings/tokens"
        echo "2. Click 'Generate new token' → 'Generate new token (classic)'"
        echo "3. Name it: 'SmartBus Push'"
        echo "4. Select scope: 'repo' (Full control of private repositories)"
        echo "5. Click 'Generate token' and copy it"
        echo ""
        read -p "Enter your GitHub username: " username
        read -sp "Enter your Personal Access Token: " token
        echo ""
        echo ""
        echo "Pushing to GitHub..."
        git push https://${username}:${token}@github.com/R-Mohith24/Smart-Bus-SIH.git main
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ Successfully pushed to GitHub!"
            echo "🔗 View your repository: https://github.com/R-Mohith24/Smart-Bus-SIH"
        else
            echo ""
            echo "❌ Push failed. Please check your credentials and try again."
        fi
        ;;
    
    2)
        echo ""
        echo "Authenticating with GitHub CLI..."
        gh auth login
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "Pushing to GitHub using gh CLI..."
            git push origin main
            
            if [ $? -eq 0 ]; then
                echo ""
                echo "✅ Successfully pushed to GitHub!"
                echo "🔗 View your repository: https://github.com/R-Mohith24/Smart-Bus-SIH"
            else
                echo ""
                echo "❌ Push failed. Please try again."
            fi
        else
            echo ""
            echo "❌ Authentication failed. Please try again."
        fi
        ;;
    
    3)
        echo "Exiting..."
        exit 0
        ;;
    
    *)
        echo "Invalid choice. Please run the script again."
        exit 1
        ;;
esac
