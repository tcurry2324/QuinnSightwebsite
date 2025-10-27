# BOSS Programs - Grant Alert Parser Documentation

## Welcome!

This directory contains everything you need to set up an automated grant tracking system for BOSS Programs using n8n.

## Quick Navigation

### Getting Started
- **[QUICK-START.md](QUICK-START.md)** - Get up and running in 15 minutes
- **[README.md](README.md)** - Complete documentation and overview
- **[workflow-template.json](workflow-template.json)** - Import this into n8n to get started quickly

### Configuration
- **[FILTER-NODE-CONFIG.md](FILTER-NODE-CONFIG.md)** - Detailed Filter node setup
- **[google-alert-parser.js](google-alert-parser.js)** - Code node JavaScript (copy/paste into n8n)

### Support
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions

## What This System Does

Automatically:
1. Fetches Google Alert emails about grant opportunities
2. Extracts grant name, URL, and other details
3. Checks for duplicates in your Google Sheet
4. Adds new grants to "BOSS Grant Tracker" spreadsheet
5. Sends email notifications to your team

## File Descriptions

### README.md
The main documentation file with:
- Complete workflow architecture
- Step-by-step setup instructions
- Google Sheet configuration
- Testing procedures
- Customization options
- Maintenance schedules

**Start here** for comprehensive understanding.

### QUICK-START.md
Condensed setup guide for experienced n8n users:
- 5-step setup process
- Configuration checklists
- Quick reference for node settings
- Common issues & fixes

**Start here** if you know n8n and want to move fast.

### google-alert-parser.js
The JavaScript code that powers the Code node:
- Decodes base64 email content
- Extracts grant URLs (filters Google tracking)
- Parses grant titles from HTML
- Handles errors gracefully
- Outputs data in Google Sheets format

**Copy this entire file** into your n8n Code node.

### FILTER-NODE-CONFIG.md
Detailed configuration for the Filter node:
- Simple and advanced filtering options
- Visual configuration guide
- Testing procedures
- Alternative filter expressions
- Performance considerations

**Reference this** when setting up the Filter node.

### workflow-template.json
Ready-to-import n8n workflow:
- Pre-configured nodes
- Proper node connections
- Sample settings

**Import this** into n8n and customize with your credentials.

**Note**: You'll need to update:
- Gmail credentials
- Google Sheets credentials
- Sheet ID
- Notification email addresses

### TROUBLESHOOTING.md
Comprehensive problem-solving guide:
- Gmail node issues
- Filter node issues
- Code node issues
- Google Sheets issues
- Performance optimization
- Debug mode instructions

**Check this** if something isn't working as expected.

## Setup Flow

```
1. Read QUICK-START.md (5 min)
   ↓
2. Import workflow-template.json into n8n (2 min)
   ↓
3. Configure credentials and settings (5 min)
   ↓
4. Copy google-alert-parser.js into Code node (1 min)
   ↓
5. Test workflow (2 min)
   ↓
6. Activate and monitor (ongoing)
```

## System Requirements

- **n8n**: Cloud or self-hosted instance
- **Google Account**: With Gmail and Sheets access
- **Google Alerts**: Pre-configured searches
- **Google Sheet**: "BOSS Grant Tracker" with proper columns

## Support Hierarchy

1. **QUICK-START.md** - Quick answers
2. **TROUBLESHOOTING.md** - Common problems
3. **README.md** - In-depth documentation
4. **Community/Email** - Personal assistance

## Version Information

- **Version**: 1.0
- **Last Updated**: October 2025
- **Maintained by**: BOSS Programs
- **Contact**: quinnsight23@gmail.com

## License

Created for BOSS Programs, a nonprofit serving economically disadvantaged youth in California.

## Contributing

To improve this system:

1. Test changes thoroughly
2. Update relevant documentation
3. Add notes to TROUBLESHOOTING.md if you encounter new issues
4. Keep code comments clear and helpful

## Project Context

**Organization**: BOSS Programs
**Mission**: Serving economically disadvantaged youth in California
**Goal**: Automate grant discovery to free up time for program delivery
**Email**: quinnsight23@gmail.com

## Next Steps

Choose your path:

### Path A: Quick Setup (Experienced Users)
1. Read [QUICK-START.md](QUICK-START.md)
2. Import [workflow-template.json](workflow-template.json)
3. Configure and activate

### Path B: Thorough Setup (First-Time Users)
1. Read [README.md](README.md) completely
2. Follow step-by-step instructions
3. Reference [FILTER-NODE-CONFIG.md](FILTER-NODE-CONFIG.md) as needed
4. Test using [TROUBLESHOOTING.md](TROUBLESHOOTING.md) if issues arise

### Path C: Custom Implementation
1. Review [README.md](README.md) for architecture
2. Study [google-alert-parser.js](google-alert-parser.js) for parsing logic
3. Customize workflow for your specific needs
4. Use components as needed

---

**Questions?** Start with the documentation files above, then reach out to quinnsight23@gmail.com

**Ready to begin?** Open [QUICK-START.md](QUICK-START.md) now!
