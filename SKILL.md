---
name: laila-rate-guard
description: Rate limit protection for Laila's social media operations. Rotates through free models to prevent 429 errors.
version: 1.0.0
author: Amrinio (for Welm team)
---

# Laila Rate Guard

A rate limit protection system designed for Laila's social media management operations.

## The Problem

Laila uses free OpenRouter models for social media content generation. These models have daily rate limits (usually 200 requests/day). When Laila hits these limits, she gets 429 errors and cannot generate content.

## The Solution

Laila Rate Guard monitors model usage and automatically switches to a backup model when approaching limits.

## Features

- **Model Rotation**: Pre-configured list of free models to cycle through
- **Usage Tracking**: Keeps count of requests per model
- **Auto-Switch**: Automatically switches when 80% of limit is reached
- **Fallback Chain**: Falls back to smart router (`openrouter/free`) as last resort

## Installation

```bash
# Copy the script to Laila's skills directory
cp rate_guard.py ~/.openclaw/workspace-laila/skills/laila-rate-guard/
```

## Usage

```python
# In Laila's session, load the module
from rate_guard import ModelRotator

# Initialize with models
rotator = ModelRotator([
    "nvidia/nemotron-3-nano-30b-a3b:free",
    "qwen/qwen3-coder:free",
    "deepseek/deepseek:free",
    "openrouter/free"
])

# Get current model
model = rotator.get_current_model()

# Record a request
rotator.record_request()

# Check if we should switch
if rotator.should_switch():
    rotator.switch_to_next()
```

## Configuration

Models are ranked by quality. The rotator moves down the list as limits are hit:

1. `nvidia/nemotron-3-nano-30b-a3b:free` - Good quality, 256K context
2. `qwen/qwen3-coder:free` - Good for coding/structured content
3. `deepseek/deepseek:free` - Strong reasoning
4. `openrouter/free` - Smart router (auto-selects best available)

## Why This Helps Laila

Laila generates daily social media content which requires multiple model calls per day. With this guard, she can:
- Generate content throughout the day without interruption
- Automatically recover from rate limits
- Continue working even when primary model is exhausted

## License

MIT
