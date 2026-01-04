# JANI - Advanced AI Personal Assistant

JANI is a sophisticated AI-powered personal assistant with voice control, file management, communication tools, and web automation capabilities.

## Security Notice

**Important**: Your OpenAI API key is now stored securely in `secrets.env` and is not committed to the repository. This prevents accidental exposure of sensitive credentials.

## Features

- 🎤 **Voice Control**: Wake word detection and voice command processing
- 📧 **Email Management**: Read and send emails via Outlook
- 📱 **WhatsApp Integration**: Send messages and files via WhatsApp Web
- 🌐 **Web Automation**: Google search, YouTube search, form filling
- 📸 **Screenshot Capture**: Full screen, window, or region screenshots
- 📁 **Smart File Management**: Organize files by type, search, and move operations
- ⏰ **Pomodoro Timer**: Built-in productivity timer
- 🎨 **Smart GUI**: Modern interface with real-time activity logging
- 🤖 **AI Brain**: GPT-4 powered command interpretation and natural language processing

## Installation

1. Install required Python packages:

   ```bash
   pip install -r requirements.txt
   ```

2. Configure your API key in `secrets.env`:

   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

3. Customize settings in `jani_config.json`

## Usage

### GUI Mode (Recommended)

```bash
python jani.py
```

### Voice Only Mode

Select option 2 when prompted during startup.

## Configuration

Edit `jani_config.json` to customize:

- Wake word
- Voice settings
- Contact information
- App shortcuts
- Folder paths
- File categories

## Security

- API keys are stored in `secrets.env` (excluded from git)
- Sensitive files are automatically added to `.gitignore`
- No credentials are committed to the repository

## Troubleshooting

If you encounter issues:

1. Check that your API key is valid in `secrets.env`
2. Ensure all required packages are installed
3. Verify microphone permissions for voice features
4. Check Outlook installation for email features

## Contributing

This project demonstrates advanced Python concepts including:

- Multithreading
- GUI development with Tkinter
- Speech recognition and synthesis
- File system operations
- Web automation
- AI integration
