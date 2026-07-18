# 🐄 AI Cattle Renamer

A desktop app that helps farmers rename and sort cattle photos by ear tag number into kraal folders. Built with Python and Tkinter — no internet required.

## The Problem
When cattle photos are sent via WhatsApp, they arrive with generic names like `WhatsApp Image 2026-06-26 at 11.57.00 AM.jpeg`. Managing hundreds of photos across multiple kraals becomes a nightmare.

## The Solution
AI Cattle Renamer lets you go through each photo pair (ear + body), type the ear tag number you see, and automatically renames and sorts everything into the right kraal folder.

**Before:**
```
WhatsApp Image 2026-06-26 at 11.57.00 AM.jpeg
WhatsApp Image 2026-06-26 at 11.57.01 AM.jpeg
```

**After:**
```
Kraal_1/
  1042_ear.jpeg
  1042_body.jpeg
  1087_ear.jpeg
  1087_body.jpeg
```

## Features
- Works completely offline — no API or internet needed
- Supports multiple kraals
- Processes ear + body photo pairs
- Never deletes original photos — only copies
- Simple desktop UI built with Tkinter

## Requirements
- Python 3.10+
- No extra libraries needed

## How to Run
```bash
python cattle_renamer_v4.py
```

## How to Use
1. Browse to your cow photos folder
2. Browse to your output folder
3. Set number of kraals
4. Click **Start Tagging**
5. For each **ear photo** — type the tag number and press Enter
6. For each **body photo** — press Enter to confirm the pair
7. Click **Save & Finish**

## Built By
[Duality UG](https://dualityug.com) — Design & Development Studio, Kampala Uganda
