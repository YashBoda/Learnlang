# InstaShare Reel Translator — MVP Product Requirements

## 1. Product Name

**InstaShare**

A React Native Android app that lets users share an Instagram Reel and understand its spoken content through synchronized **Original, English, and Romanized captions**.

---

## 2. Target User

Users who watch Instagram Reels in languages they do not understand, especially users who want a quick English or Romanized representation of spoken content.

---

## 3. Problem

Users currently need to manually copy, translate, or use external tools to understand foreign-language Reel content.

**Reel Translator** simplifies this by automatically converting spoken Reel audio into synchronized captions.

---

## 4. Goal

Build a simple MVP that allows users to:

**Instagram Reel → Share to App → Process → Generate Captions → Watch with Synchronized Captions**

The core requirement is that **Original, English, and Romanized captions remain synchronized with the video.**

---

## 5. Core Features

- Instagram Reel sharing via **Android Share Intent**
- Reel URL validation
- Automatic language detection
- Speech-to-text
- Original-language captions
- English translation
- Romanized captions
- Timestamp synchronization
- Video player
- Caption mode switching
- Processing status
- Basic history
- Error handling
- Crash monitoring

### Caption Modes

- **Original**
- **English**
- **Romanized**

The user does **not** manually select a target language. These three layers are generated automatically.

---

## 6. MVP

### Platform

**Android only**

### MVP Screens

1. **Home** — Share a Reel
2. **Processing** — Stage-based processing status
3. **Reel Player** — Video + captions
4. **History** — Basic processed Reel history

### MVP Pipeline

```text
Instagram
    ↓
Android Share Sheet
    ↓
React Native
    ↓
Backend
    ↓
Speech-to-Text
    ↓
Translation
    ↓
Romanization
    ↓
Timestamped Captions
    ↓
Video Player
```

---

## 7. Out of Scope

The following should **not** be included in V1:

- User accounts / Login
- Subscriptions
- Push notifications
- iOS Share Extension
- Multiple social platforms
- Device video upload
- AI voice dubbing
- Voice cloning
- Caption editing
- Social features
- Multiple target languages
- Cloud history
- Favorites
- Advanced subtitle customization

---

## 8. Success Criteria

The MVP is successful when a user can:

1. Open an Instagram Reel
2. Share it with Reel Translator
3. Wait for processing
4. Open the processed Reel
5. View Original captions
6. Switch to English
7. Switch to Romanized
8. Watch the Reel with captions remaining synchronized

### Primary Success Metric

**All three caption layers must remain accurately synchronized with the Reel audio/video.**

---

## Product Principle

> **Keep V1 brutally simple.**

The product should focus on one job:

> **Share an Instagram Reel and understand it through synchronized Original, English, and Romanized captions.**

Everything that does not directly improve this core experience should stay out of Version 1.
