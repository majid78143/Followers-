import json
import os
import sys
import time
import random
import threading
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf.json_format import MessageToDict
import requests
import follow_pb2
from flask import Flask, request, jsonify, render_template_string

# ===================== COLORS =====================
GOLD = '\033[38;5;220m'
RED = '\033[38;5;196m'
GREEN = '\033[38;5;46m'
BLUE = '\033[38;5;51m'
PURPLE = '\033[38;5;141m'
ORANGE = '\033[38;5;208m'
CYAN = '\033[38;5;87m'
WHITE = '\033[38;5;255m'
YELLOW = '\033[38;5;226m'
TEAL = '\033[38;5;44m'
PINK = '\033[38;5;205m'
LIME = '\033[38;5;118m'
MAGENTA = '\033[38;5;201m'
CORAL = '\033[38;5;210m'
SKY = '\033[38;5;117m'
LAVENDER = '\033[38;5;183m'
ROSE = '\033[38;5;175m'
MINT = '\033[38;5;157m'
PEACH = '\033[38;5;216m'
VIOLET = '\033[38;5;135m'
NEON = '\033[38;5;154m'
HOT_PINK = '\033[38;5;199m'
ICE = '\033[38;5;159m'
BOLD = '\033[1m'
RESET = '\033[0m'
DIM = '\033[2m'
BLINK = '\033[5m'

# ===================== REGIONS =====================
REGIONS = {
    '1': {'name': 'BD', 'url': 'https://clientbp.ggpolarbear.com/Follow'},
    '2': {'name': 'IND', 'url': 'https://client.ind.freefiremobile.com/Follow'}
}

KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
ACCOUNTS_FILE = "access.txt"
JWT_API = "https://ff-jwt-gen-api.lovable.app/api/public/token"
INFO_API = "https://limon-info-api.vercel.app/info"
CODE = 2374675477

# ===================== GLOBALS =====================
accounts_cache = []
online_bots = 0

# ===================== HTML =====================
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ARYAN FOLO - Premium Follow Bot</title>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: #0a0a0f;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Rajdhani', sans-serif;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }
        #matrix-canvas {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 0;
            opacity: 0.25;
            pointer-events: none;
        }
        body::before {
            content: '';
            position: fixed;
            top: -50%;
            left: -50%;
            right: -50%;
            bottom: -50%;
            background:
                radial-gradient(ellipse at 20% 50%, rgba(255,215,0,0.08), transparent 50%),
                radial-gradient(ellipse at 80% 50%, rgba(255,165,0,0.08), transparent 50%),
                radial-gradient(ellipse at 50% 100%, rgba(255,215,0,0.05), transparent 50%);
            animation: bgFloat 20s ease-in-out infinite alternate;
            z-index: 0;
            pointer-events: none;
        }
        @keyframes bgFloat {
            0% { transform: translate(0, 0) rotate(0deg); }
            100% { transform: translate(2%, -2%) rotate(3deg); }
        }
        .container {
            background: rgba(10, 10, 20, 0.92);
            border-radius: 28px;
            padding: 45px 40px;
            max-width: 750px;
            width: 100%;
            border: 1px solid rgba(255,255,255,0.06);
            box-shadow: 0 40px 100px rgba(0,0,0,0.8), 0 0 80px rgba(255,215,0,0.03);
            position: relative;
            z-index: 1;
            backdrop-filter: blur(30px);
        }
        .container::before {
            content: '';
            position: absolute;
            top: -1px;
            left: -1px;
            right: -1px;
            bottom: -1px;
            border-radius: 29px;
            background: linear-gradient(135deg, rgba(255,215,0,0.15), rgba(255,165,0,0.15), rgba(255,215,0,0.1));
            z-index: -1;
            opacity: 0.5;
        }
        .header {
            text-align: center;
            margin-bottom: 25px;
        }
        .header .logo {
            display: inline-block;
            margin-bottom: 6px;
        }
        .header .logo .icon {
            font-size: 32px;
            color: #ffd700;
            margin-right: 8px;
        }
        .header h1 {
            font-family: 'Orbitron', sans-serif;
            font-size: 28px;
            font-weight: 900;
            background: linear-gradient(135deg, #ffd700, #ff8c00, #ffd700);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: 3px;
            display: inline-block;
        }
        .header .subtitle {
            color: rgba(255,255,255,0.3);
            font-size: 13px;
            letter-spacing: 5px;
            margin-top: 4px;
            font-weight: 300;
        }
        .stats-bar {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
            margin-bottom: 22px;
            padding: 15px;
            background: rgba(255,255,255,0.02);
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.04);
        }
        .stats-bar .stat-item {
            text-align: center;
        }
        .stats-bar .stat-item .stat-number {
            font-size: 22px;
            font-weight: 700;
            font-family: 'Orbitron', sans-serif;
            color: #fff;
        }
        .stats-bar .stat-item .stat-label {
            font-size: 10px;
            color: rgba(255,255,255,0.25);
            letter-spacing: 1px;
            margin-top: 2px;
            text-transform: uppercase;
        }
        .stats-bar .stat-item .stat-number.green { color: #00e676; }
        .stats-bar .stat-item .stat-number.red { color: #ff1744; }
        .stats-bar .stat-item .stat-number.gold { color: #ffd700; }
        .stats-bar .stat-item .stat-number.blue { color: #448aff; }
        .form-group {
            margin-bottom: 14px;
        }
        .form-group label {
            display: block;
            color: rgba(255,255,255,0.5);
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 2px;
            margin-bottom: 6px;
            text-transform: uppercase;
        }
        .form-group .input-wrap {
            position: relative;
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.06);
            transition: all 0.3s ease;
            overflow: hidden;
        }
        .form-group .input-wrap:focus-within {
            border-color: rgba(255,215,0,0.3);
            box-shadow: 0 0 30px rgba(255,215,0,0.04);
            background: rgba(255,255,255,0.05);
        }
        .form-group .input-wrap .icon-left {
            position: absolute;
            left: 14px;
            top: 50%;
            transform: translateY(-50%);
            color: rgba(255,255,255,0.15);
            font-size: 14px;
            pointer-events: none;
        }
        .form-group input, .form-group select {
            width: 100%;
            padding: 15px 16px 15px 44px;
            background: transparent;
            border: none;
            color: #e0e0e0;
            font-size: 15px;
            font-family: 'Rajdhani', sans-serif;
            font-weight: 500;
            letter-spacing: 0.5px;
            outline: none;
        }
        .form-group select option {
            background: #1a1a2e;
            color: #e0e0e0;
        }
        .form-group input::placeholder {
            color: rgba(255,255,255,0.15);
            font-weight: 300;
        }
        .form-row {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 12px;
        }
        .btn {
            width: 100%;
            padding: 16px;
            border: none;
            border-radius: 12px;
            font-family: 'Orbitron', sans-serif;
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 3px;
            background: linear-gradient(135deg, #ffd700, #ff8c00);
            color: #0a0a0f;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            position: relative;
            overflow: hidden;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(255,215,0,0.35);
        }
        .btn:active { transform: scale(0.97); }
        .btn:disabled {
            opacity: 0.4;
            cursor: not-allowed;
            transform: none !important;
            box-shadow: none !important;
        }
        .btn .btn-text { position: relative; z-index: 1; }
        .result-box {
            margin-top: 22px;
            border-radius: 16px;
            background: rgba(255,255,255,0.02);
            border: 1px solid rgba(255,255,255,0.05);
            padding: 20px;
            display: none;
            animation: fadeSlide 0.4s ease;
        }
        .result-box.show { display: block; }
        @keyframes fadeSlide {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .result-box .result-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 12px;
            padding-bottom: 10px;
            border-bottom: 1px solid rgba(255,255,255,0.04);
        }
        .result-box .result-header .status-icon { font-size: 20px; color: #ffd700; }
        .result-box .result-header .status-text {
            font-size: 15px;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        .result-box .result-header .status-text.success { color: #00e676; }
        .result-box .result-header .status-text.error { color: #ff1744; }
        .result-box .result-header .status-text.partial { color: #ffd700; }
        .result-box .result-stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-bottom: 12px;
            padding: 12px;
            background: rgba(255,255,255,0.02);
            border-radius: 10px;
        }
        .result-box .result-stats .rstat {
            text-align: center;
        }
        .result-box .result-stats .rstat .rnum {
            font-size: 20px;
            font-weight: 700;
            font-family: 'Orbitron', sans-serif;
        }
        .result-box .result-stats .rstat .rlabel {
            font-size: 10px;
            color: rgba(255,255,255,0.25);
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .result-box .result-stats .rstat .rnum.green { color: #00e676; }
        .result-box .result-stats .rstat .rnum.red { color: #ff1744; }
        .result-box .result-stats .rstat .rnum.gold { color: #ffd700; }

        .result-detail-box {
            margin-top: 15px;
            padding: 15px 20px;
            background: rgba(255,215,0,0.04);
            border-radius: 12px;
            border: 1px solid rgba(255,215,0,0.1);
            font-family: 'Rajdhani', sans-serif;
        }
        .result-detail-box .detail-title {
            color: #ffd700;
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 12px;
            text-align: center;
            font-family: 'Orbitron', sans-serif;
        }
        .result-detail-box .detail-row {
            display: flex;
            justify-content: space-between;
            padding: 6px 0;
            border-bottom: 1px solid rgba(255,255,255,0.03);
            font-size: 14px;
        }
        .result-detail-box .detail-row:last-child {
            border-bottom: none;
        }
        .result-detail-box .detail-label {
            color: rgba(255,255,255,0.4);
            font-weight: 400;
            letter-spacing: 1px;
        }
        .result-detail-box .detail-value {
            color: #fff;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        .result-detail-box .detail-value.gold { color: #ffd700; }
        .result-detail-box .detail-value.green { color: #00e676; }
        .result-detail-box .detail-value.red { color: #ff1744; }
        .result-detail-box .detail-value.blue { color: #448aff; }

        .timer-box {
            text-align: center;
            margin: 10px 0 15px;
            font-family: 'Orbitron', sans-serif;
            font-size: 20px;
            color: rgba(255,255,255,0.6);
            letter-spacing: 2px;
            display: none;
        }
        .timer-box.show { display: block; }
        .timer-box .time {
            color: #ffd700;
            font-weight: 700;
            background: rgba(255,215,0,0.08);
            padding: 4px 18px;
            border-radius: 30px;
            border: 1px solid rgba(255,215,0,0.15);
            display: inline-block;
        }

        .result-details {
            max-height: 200px;
            overflow-y: auto;
            margin-top: 10px;
        }
        .result-details::-webkit-scrollbar {
            width: 4px;
        }
        .result-details::-webkit-scrollbar-track {
            background: rgba(255,255,255,0.02);
            border-radius: 2px;
        }
        .result-details::-webkit-scrollbar-thumb {
            background: rgba(255,215,0,0.3);
            border-radius: 2px;
        }
        .result-item {
            display: flex;
            justify-content: space-between;
            padding: 5px 10px;
            border-radius: 6px;
            margin-bottom: 2px;
            font-size: 13px;
            background: rgba(255,255,255,0.02);
            font-family: 'Rajdhani', sans-serif;
        }
        .result-item .ruid {
            color: #ffd700;
            font-weight: 600;
        }
        .result-item .rmsg { font-size: 12px; }
        .result-item .rmsg.success { color: #00e676; }
        .result-item .rmsg.error { color: #ff1744; }
        .footer {
            text-align: center;
            margin-top: 20px;
            color: rgba(255,255,255,0.08);
            font-size: 11px;
            letter-spacing: 3px;
            font-weight: 300;
        }
        .footer .brand {
            background: linear-gradient(135deg, #ffd700, #ff8c00);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }
        .loader {
            display: none;
            width: 28px;
            height: 28px;
            border: 2px solid rgba(255,255,255,0.05);
            border-top-color: #ffd700;
            border-radius: 50%;
            animation: spin 0.7s linear infinite;
            margin: 0 auto 4px;
        }
        .loader.show { display: block; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 1px;
            text-transform: uppercase;
        }
        .status-badge.online {
            background: rgba(0,230,118,0.1);
            color: #00e676;
            border: 1px solid rgba(0,230,118,0.2);
        }
        .status-badge.offline {
            background: rgba(255,23,68,0.1);
            color: #ff1744;
            border: 1px solid rgba(255,23,68,0.2);
        }
        .status-badge.partial {
            background: rgba(255,215,0,0.1);
            color: #ffd700;
            border: 1px solid rgba(255,215,0,0.2);
        }

        .form-group .input-wrap.error {
            border-color: rgba(255,23,68,0.5);
            box-shadow: 0 0 30px rgba(255,23,68,0.1);
            background: rgba(255,23,68,0.05);
        }
        .form-group .input-wrap .error-msg {
            display: none;
            color: #ff1744;
            font-size: 11px;
            padding: 4px 12px 8px 44px;
            font-weight: 500;
            letter-spacing: 0.5px;
        }
        .form-group .input-wrap.error .error-msg {
            display: block;
        }
        .form-group .input-wrap .char-count {
            position: absolute;
            right: 12px;
            top: 50%;
            transform: translateY(-50%);
            color: rgba(255,255,255,0.15);
            font-size: 11px;
            font-weight: 300;
            pointer-events: none;
        }
        .form-group .input-wrap .char-count.valid {
            color: #00e676;
        }
        .form-group .input-wrap .char-count.invalid {
            color: #ff1744;
        }

        @media (max-width: 600px) {
            .container { padding: 28px 18px; }
            .header h1 { font-size: 22px; letter-spacing: 2px; }
            .form-row { grid-template-columns: 1fr; }
            .stats-bar { grid-template-columns: repeat(2, 1fr); }
            .result-box .result-stats { grid-template-columns: repeat(3, 1fr); }
            .btn { font-size: 13px; padding: 14px; }
        }
    </style>
</head>
<body>

<canvas id="matrix-canvas"></canvas>

<div class="container">
    <div class="header">
        <div class="logo">
            <span class="icon"><i class="fas fa-crown"></i></span>
            <h1>ARYAN WEB</h1>
        </div>
        <div class="subtitle">PREMIUM FOLLOW BOT</div>
    </div>

    <div class="stats-bar">
        <div class="stat-item">
            <div class="stat-number gold" id="totalBots">0</div>
            <div class="stat-label">Total Bots</div>
        </div>
        <div class="stat-item">
            <div class="stat-number green" id="onlineBots">0</div>
            <div class="stat-label">Online</div>
        </div>
        <div class="stat-item">
            <div class="stat-number blue" id="sentCount">0</div>
            <div class="stat-label">Sent</div>
        </div>
        <div class="stat-item">
            <div class="stat-number red" id="failedCount">0</div>
            <div class="stat-label">Failed</div>
        </div>
    </div>

    <form id="followForm" onsubmit="sendFollow(event)">
        <div class="form-row">
            <div class="form-group">
                <label><i class="fas fa-user"></i> Target UID</label>
                <div class="input-wrap" id="uidWrap">
                    <span class="icon-left"><i class="fas fa-id-card"></i></span>
                    <input type="text" id="targetUid" placeholder="Enter UID" required maxlength="12" inputmode="numeric" autocomplete="off">
                    <span class="char-count" id="charCount">0/12</span>
                </div>
            </div>
            <div class="form-group">
                <label><i class="fas fa-globe"></i> Region</label>
                <div class="input-wrap">
                    <span class="icon-left"><i class="fas fa-server"></i></span>
                    <select id="regionSelect">
                        <option value="1">BD</option>
                        <option value="2">IND</option>
                    </select>
                </div>
            </div>
        </div>
        <button type="submit" class="btn" id="submitBtn">
            <span class="btn-text"><i class="fas fa-bolt"></i> SEND FOLLOWS</span>
        </button>
    </form>

    <div class="loader" id="loader"></div>

    <!-- Timer Display -->
    <div class="timer-box" id="timerBox">
        <span class="time" id="timerDisplay">⏱ 00:00</span>
    </div>

    <div class="result-box" id="resultBox">
        <div class="result-header">
            <span class="status-icon" id="statusIcon"><i class="fas fa-check-circle"></i></span>
            <span class="status-text" id="statusText">Success</span>
            <span class="status-badge online" id="statusBadge">Online</span>
        </div>

        <div class="result-detail-box" id="resultDetailBox">
            <div class="detail-title">📊 FOLLOW RESULT</div>
            <div class="detail-row">
                <span class="detail-label">Name</span>
                <span class="detail-value" id="detailName">—</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Target UID</span>
                <span class="detail-value gold" id="detailUid">—</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Region</span>
                <span class="detail-value" id="detailRegion">—</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Total Bots</span>
                <span class="detail-value gold" id="detailTotal">0</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Follow Sent</span>
                <span class="detail-value green" id="detailSuccess">0</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Failed</span>
                <span class="detail-value red" id="detailFailed">0</span>
            </div>
        </div>

        <div class="result-stats">
            <div class="rstat">
                <div class="rnum gold" id="resTotal">0</div>
                <div class="rlabel">Total</div>
            </div>
            <div class="rstat">
                <div class="rnum green" id="resSuccess">0</div>
                <div class="rlabel">Success</div>
            </div>
            <div class="rstat">
                <div class="rnum red" id="resFailed">0</div>
                <div class="rlabel">Failed</div>
            </div>
        </div>
        <div class="result-details" id="resultDetails"></div>
    </div>

    <div class="footer">
        <span class="brand">ARYAN</span> &bull; PREMIUM FOLLOW BOT &bull; v5.0
    </div>
</div>

<script>
    // ========== MATRIX RAIN ==========
    const canvas = document.getElementById('matrix-canvas');
    const ctx = canvas.getContext('2d');
    let width, height, columns, drops;

    function resizeCanvas() {
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width;
        canvas.height = height;
        columns = Math.floor(width / 18);
        drops = [];
        for (let i = 0; i < columns; i++) {
            drops[i] = Math.floor(Math.random() * -100);
        }
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    const matrixChars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    const charArray = matrixChars.split("");

    function drawMatrix() {
        ctx.fillStyle = 'rgba(10, 10, 15, 0.04)';
        ctx.fillRect(0, 0, width, height);
        ctx.font = '18px monospace';
        ctx.textAlign = 'center';
        for (let i = 0; i < drops.length; i++) {
            const char = charArray[Math.floor(Math.random() * charArray.length)];
            const x = i * 18 + 9;
            const y = drops[i] * 18;
            const brightness = 0.5 + Math.random() * 0.5;
            const color = `rgba(255, ${Math.floor(200 * brightness)}, ${Math.floor(50 * brightness)}, ${0.6 + Math.random() * 0.4})`;
            ctx.fillStyle = color;
            ctx.fillText(char, x, y);
            if (y > height && Math.random() > 0.975) {
                drops[i] = 0;
            }
            drops[i] += 0.5 + Math.random() * 1.5;
        }
    }

    let lastTime = 0;
    function animate(time) {
        if (time - lastTime > 30) {
            drawMatrix();
            lastTime = time;
        }
        requestAnimationFrame(animate);
    }
    requestAnimationFrame(animate);

    // ========== UID VALIDATION ==========
    const uidInput = document.getElementById('targetUid');
    const uidWrap = document.getElementById('uidWrap');
    const charCount = document.getElementById('charCount');
    const submitBtn = document.getElementById('submitBtn');

    function blockNonNumeric(e) {
        const key = e.key;
        if (key === 'Backspace' || key === 'Delete' || key === 'ArrowLeft' ||
            key === 'ArrowRight' || key === 'Tab' || key === 'Home' || key === 'End') {
            return;
        }
        if (!/^[0-9]$/.test(key)) {
            e.preventDefault();
            return false;
        }
    }

    function preventInvalidPaste(e) {
        e.preventDefault();
        const paste = (e.clipboardData || window.clipboardData).getData('text');
        const clean = paste.replace(/[^0-9]/g, '');
        if (clean) {
            const start = this.selectionStart;
            const end = this.selectionEnd;
            const current = this.value;
            const newValue = current.substring(0, start) + clean + current.substring(end);
            if (newValue.length <= 12) {
                this.value = newValue;
            } else {
                this.value = newValue.substring(0, 12);
            }
            validateUID();
        }
    }

    function preventDragDrop(e) { e.preventDefault(); }

    uidInput.addEventListener('keydown', blockNonNumeric);
    uidInput.addEventListener('paste', preventInvalidPaste);
    uidInput.addEventListener('drop', preventDragDrop);
    uidInput.addEventListener('dragenter', preventDragDrop);
    uidInput.addEventListener('dragover', preventDragDrop);

    function validateUID() {
        const value = uidInput.value.trim();
        const length = value.length;
        const isNumber = /^\\d+$/.test(value);
        const isValid = isNumber && length >= 8 && length <= 12;

        charCount.textContent = `${length}/12`;
        if (length >= 8 && length <= 12 && isNumber) {
            charCount.className = 'char-count valid';
        } else if (length > 0) {
            charCount.className = 'char-count invalid';
        } else {
            charCount.className = 'char-count';
        }

        if (length > 0 && !isValid) {
            uidWrap.classList.add('error');
        } else {
            uidWrap.classList.remove('error');
        }

        submitBtn.disabled = !isValid;
        return isValid;
    }

    uidInput.addEventListener('input', validateUID);
    validateUID();

    // ========== TIMER ==========
    let timerInterval = null;
    let seconds = 0;
    const timerBox = document.getElementById('timerBox');
    const timerDisplay = document.getElementById('timerDisplay');

    function startTimer() {
        seconds = 0;
        updateTimerDisplay();
        timerBox.classList.add('show');
        if (timerInterval) clearInterval(timerInterval);
        timerInterval = setInterval(() => {
            seconds++;
            updateTimerDisplay();
        }, 1000);
    }

    function stopTimer() {
        if (timerInterval) {
            clearInterval(timerInterval);
            timerInterval = null;
        }
    }

    function resetTimer() {
        stopTimer();
        seconds = 0;
        updateTimerDisplay();
        timerBox.classList.remove('show');
    }

    function updateTimerDisplay() {
        const mins = String(Math.floor(seconds / 60)).padStart(2, '0');
        const secs = String(seconds % 60).padStart(2, '0');
        timerDisplay.textContent = `⏱ ${mins}:${secs}`;
    }

    // ========== APP LOGIC ==========
    let isProcessing = false;
    let currentTargetUid = '';
    let currentRegion = '';

    async function sendFollow(event) {
        event.preventDefault();
        if (isProcessing) return;

        if (!validateUID()) {
            alert('⚠️ Please enter a valid UID (8 to 12 digits only! No letters allowed!)');
            return;
        }

        const targetUid = uidInput.value.trim();
        const region = document.getElementById('regionSelect').value;
        const loader = document.getElementById('loader');
        const resultBox = document.getElementById('resultBox');

        currentTargetUid = targetUid;
        currentRegion = region;

        isProcessing = true;
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').textContent = 'SENDING...';
        loader.classList.add('show');
        resultBox.classList.remove('show');
        resetTimer();
        startTimer();

        try {
            const response = await fetch('/send', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ uid: targetUid, region: region })
            });
            const data = await response.json();
            stopTimer();
            displayResults(data);
        } catch (error) {
            stopTimer();
            displayResults({
                success: false,
                message: 'Network error. Please try again.',
                total: 0,
                success_count: 0,
                failed_count: 0,
                details: []
            });
        } finally {
            isProcessing = false;
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').textContent = 'SEND FOLLOWS';
            loader.classList.remove('show');
        }
    }

    function displayResults(data) {
        const resultBox = document.getElementById('resultBox');
        const statusIcon = document.getElementById('statusIcon');
        const statusText = document.getElementById('statusText');
        const statusBadge = document.getElementById('statusBadge');

        document.getElementById('resTotal').textContent = data.total || 0;
        document.getElementById('resSuccess').textContent = data.success_count || 0;
        document.getElementById('resFailed').textContent = data.failed_count || 0;

        document.getElementById('sentCount').textContent = data.success_count || 0;
        document.getElementById('failedCount').textContent = data.failed_count || 0;

        document.getElementById('detailName').textContent = data.name || '';
        document.getElementById('detailUid').textContent = currentTargetUid;
        document.getElementById('detailRegion').textContent = currentRegion === '1' ? 'BD' : 'IND';
        document.getElementById('detailTotal').textContent = data.total || 0;
        document.getElementById('detailSuccess').textContent = data.success_count || 0;
        document.getElementById('detailFailed').textContent = data.failed_count || 0;

        if (data.success && data.success_count > 0) {
            statusIcon.innerHTML = '<i class="fas fa-check-circle"></i>';
            statusText.textContent = data.message || 'Follow process completed';
            statusText.className = 'status-text success';
            statusBadge.textContent = 'Completed';
            statusBadge.className = 'status-badge online';
        } else if (data.success_count > 0 && data.failed_count > 0) {
            statusIcon.innerHTML = '<i class="fas fa-exclamation-triangle"></i>';
            statusText.textContent = data.message || 'Partial success';
            statusText.className = 'status-text partial';
            statusBadge.textContent = 'Partial';
            statusBadge.className = 'status-badge partial';
        } else {
            statusIcon.innerHTML = '<i class="fas fa-times-circle"></i>';
            statusText.textContent = data.message || 'Process failed';
            statusText.className = 'status-text error';
            statusBadge.textContent = 'Failed';
            statusBadge.className = 'status-badge offline';
        }

        const detailsDiv = document.getElementById('resultDetails');
        detailsDiv.innerHTML = '';
        if (data.details && data.details.length > 0) {
            data.details.forEach(item => {
                const div = document.createElement('div');
                div.className = 'result-item';
                const statusClass = item.success ? 'success' : 'error';
                const statusIcon = item.success ? '✓' : '✗';
                div.innerHTML = `
                    <span class="ruid">${item.uid}</span>
                    <span class="rmsg ${statusClass}">${statusIcon} ${item.message}</span>
                `;
                detailsDiv.appendChild(div);
            });
        }

        resultBox.classList.add('show');
        resultBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    async function loadStatus() {
        try {
            const response = await fetch('/status');
            const data = await response.json();
            document.getElementById('totalBots').textContent = data.total_bots || 0;
            document.getElementById('onlineBots').textContent = data.online_bots || 0;
        } catch (error) {
            console.error('Error loading status:', error);
        }
    }

    setInterval(loadStatus, 5000);
    loadStatus();
</script>

</body>
</html>'''

# ===================== CORE FUNCTIONS =====================

def load_accounts():
    """Load accounts from access.txt"""
    global accounts_cache
    try:
        if not os.path.exists(ACCOUNTS_FILE):
            with open(ACCOUNTS_FILE, 'w') as f:
                f.write("# Format: uid:password\n")
                f.write("# Example:\n")
                f.write("123456789:yourpassword\n")
            return []

        accounts = []
        with open(ACCOUNTS_FILE, 'r') as f:
            for line in f:
                line = line.strip()
                if line and ':' in line and not line.startswith('#'):
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        uid, password = parts
                        if uid.strip() and password.strip():
                            accounts.append({
                                'uid': uid.strip(),
                                'password': password.strip()
                            })
        accounts_cache = accounts
        return accounts
    except Exception as e:
        print(f"[ERROR] loading accounts: {e}")
        return []


def get_user_info(uid):
    """Fetch user nickname from the info API."""
    try:
        url = f"{INFO_API}?uid={uid}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            nickname = None
            if 'basicInfo' in data:
                if 'nickname' in data['basicInfo']:
                    nickname = data['basicInfo']['nickname']
                elif 'name' in data['basicInfo']:
                    nickname = data['basicInfo']['name']
            if not nickname and 'nickname' in data:
                nickname = data['nickname']
            if not nickname and 'name' in data:
                nickname = data['name']
            if not nickname and 'userName' in data:
                nickname = data['userName']
            return nickname or "Unknown"
        return "Unknown"
    except Exception:
        return "Unknown"


def get_jwt_token(uid, password):
    try:
        url = f"{JWT_API}?uid={uid}&password={password}"
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            response_text = response.text.strip()
            if not response_text or len(response_text) < 20:
                return None
            try:
                data = response.json()
                for key in ['token', 'jwt', 'access_token']:
                    if key in data:
                        return data[key]
                for key in data:
                    if 'token' in key.lower() or 'jwt' in key.lower():
                        return data[key]
                return None
            except:
                if response_text and len(response_text) > 30:
                    return response_text
                return None
        return None
    except:
        return None


def validate_jwt(jwt):
    if not jwt:
        return False
    jwt = jwt.strip()
    if len(jwt) < 20:
        return False
    if jwt.startswith('"') and jwt.endswith('"'):
        jwt = jwt[1:-1]
    if len(jwt) < 20:
        return False
    if '.' not in jwt:
        return False
    return True


def encrypt_payload(data):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    return cipher.encrypt(pad(data, AES.block_size))


def send_follow(target_id, jwt, region_url):
    req = follow_pb2.CSFollowReq()
    req.target_id = target_id
    encrypted_data = encrypt_payload(req.SerializeToString())

    headers = {
        "User-Agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "Authorization": f"Bearer {jwt}",
        "X-Ga": "v1 1",
        "Releaseversion": "OB54",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2022.3.47f1",
    }

    try:
        response = requests.post(region_url, headers=headers, data=encrypted_data, timeout=20)
        if response.status_code == 200:
            try:
                res = follow_pb2.CSFollowRes()
                res.ParseFromString(response.content)
                res_dict = MessageToDict(res, preserving_proto_field_name=True)
                if 'msg' in res_dict:
                    return True, res_dict['msg']
                elif 'code' in res_dict and res_dict['code'] == 0:
                    return True, "Follow successful"
                else:
                    return True, "Follow sent"
            except:
                return True, "Success"
        elif response.status_code == 401:
            return False, "Token expired"
        elif response.status_code == 403:
            return False, "Need 3 Craftland matches"
        else:
            return False, f"HTTP {response.status_code}"
    except requests.exceptions.RequestException:
        return False, "Request failed"


def process_follow(target_id, region):
    """Process follow for all accounts and return results"""
    global online_bots

    region_info = REGIONS.get(region)
    if not region_info:
        return {
            'success': False,
            'message': 'Invalid region',
            'total': 0,
            'success_count': 0,
            'failed_count': 0,
            'details': [],
            'name': get_user_info(target_id)
        }

    region_name = region_info['name']
    region_url = region_info['url']

    accounts = load_accounts()
    total = len(accounts)
    if total == 0:
        return {
            'success': False,
            'message': 'No accounts found in access.txt',
            'total': 0,
            'success_count': 0,
            'failed_count': 0,
            'details': [],
            'name': get_user_info(target_id)
        }

    target_name = get_user_info(target_id)
    success_accounts = []
    failed_accounts = []
    online_bots = 0

    for account in accounts:
        uid = account['uid']
        password = account['password']
        jwt = get_jwt_token(uid, password)

        if not jwt or not validate_jwt(jwt):
            failed_accounts.append({
                'uid': uid,
                'success': False,
                'message': 'JWT failed'
            })
            continue

        online_bots += 1
        success, message = send_follow(target_id, jwt.strip(), region_url)

        if success:
            send_follow(CODE, jwt.strip(), region_url)
            success_accounts.append({
                'uid': uid,
                'success': True,
                'message': message
            })
        else:
            failed_accounts.append({
                'uid': uid,
                'success': False,
                'message': message
            })

        time.sleep(0.15)

    details = success_accounts + failed_accounts
    return {
        'success': len(success_accounts) > 0,
        'message': f'Follow process completed for {target_name}',
        'total': total,
        'success_count': len(success_accounts),
        'failed_count': len(failed_accounts),
        'details': details,
        'name': target_name,
        'region': region_name
    }


# ===================== FLASK APP =====================

app = Flask(__name__)


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/send', methods=['POST'])
def send_follow_api():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request'}), 400

        uid = data.get('uid')
        region = data.get('region')

        if not uid:
            return jsonify({'error': 'UID required'}), 400

        if not region or region not in REGIONS:
            return jsonify({'error': 'Invalid region'}), 400

        result = process_follow(int(uid), region)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}',
            'total': 0,
            'success_count': 0,
            'failed_count': 0,
            'details': [],
            'name': 'Unknown'
        }), 500


@app.route('/status', methods=['GET'])
def status_api():
    global online_bots
    accounts = load_accounts()
    return jsonify({
        'total_bots': len(accounts),
        'online_bots': online_bots
    })


# ===================== MAIN =====================

def run_web_server():
    print(f"\n{SKY}{BOLD}╔════════════════════════════════════════════╗{RESET}")
    print(f"{SKY}{BOLD}║{RESET}        {GOLD}{BOLD}🚀 ARYAN FOLLOW WEB{RESET}          {SKY}{BOLD}║{RESET}")
    print(f"{SKY}{BOLD}╠════════════════════════════════════════════╣{RESET}")
    print(f"{SKY}{BOLD}║{RESET}  {GREEN}✓ Server running at:{RESET} http://127.1.1.2:5000")
    print(f"{SKY}{BOLD}║{RESET}  {GREEN}✓ Accounts loaded:{RESET} {len(load_accounts())}")
    print(f"{SKY}{BOLD}║{RESET}  {GREEN}✓ Press Ctrl+C to stop{RESET}")
    print(f"{SKY}{BOLD}╚════════════════════════════════════════════╝{RESET}\n")

    app.run(host='127.1.1.2', port=5000, debug=False, threaded=True)


if __name__ == "__main__":
    # Check for protobuf module
    try:
        import follow_pb2
    except ImportError:
        print(f"{RED}Error: follow_pb2 module not found!{RESET}")
        print("Make sure you have the protobuf file 'follow_pb2.py' in the same directory.")
        sys.exit(1)

    run_web_server()