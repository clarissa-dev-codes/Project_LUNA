document.addEventListener('DOMContentLoaded', () => {
    startDashboardClock();
    initializeTerminalInput();
    setupScratchpadAutoSave(); //the saver pipeline
    setupMoonInteraction(); //for the interactive moon in the middle (LUNA)

    //loads the saved widget visibility on startup
    window.addEventListener('pywebviewready', async () => {
        try {
            const config = await window.pywebview.api.get_config();
            if (config && config.dashboard_widgets) {
                applyWidgetVisibility(config.dashboard_widgets);
            }
        } catch (err) {}
    });
});

function setupMoonInteraction() {
    const moonCore = document.getElementById('luna-core');
    const terminalFeed = document.getElementById('terminal-feed');
    if (!moonCore || !terminalFeed) return;

    let isListening = false;

    moonCore.addEventListener('click', async() => {
        isListening = !isListening;

        // Generate a localized clean timestamp
        const timeNow = new Date().toTimeString().split(' ')[0];

        //gets saved title
        let userTitle = "Ma'am";
        if (window.pywebview && window.pywebview.api){
            try{
                const config = await window.pywebview.api.get_config();
                if (config && config.user_preferences && config.user_preferences.title){
                    userTitle = config.user_preferences.title;
                }
            } catch (err) {}
        }

        if (isListening) {
            // Switch classes to fire off the active listening pulse animation
            moonCore.classList.remove('state-idle');
            moonCore.classList.add('state-listening');

            // Log the action to the terminal view window
            terminalFeed.innerHTML += `<br>[${timeNow}] <span style="color: #ffffff;">Luna:</span> Systems alert. Listening mode active...`;
        } else {
            // Revert back to the calm breathing loop
            moonCore.classList.remove('state-listening');
            moonCore.classList.add('state-idle');

            terminalFeed.innerHTML += `<br>[${timeNow}] <span style="color: var(--card-slate-shadow);">Luna:</span> Standing by, ${userTitle}.`;
        }

        // Automatically scroll the terminal feed to the bottom so logs stay visible
        terminalFeed.scrollTop = terminalFeed.scrollHeight;

        // Send a quick notification back to the Python terminal log too
        if (window.pywebview) {
            pywebview.api.send_to_terminal(`State switched. Active listening: ${isListening}`);
        }
    });
}

function setupScratchpadAutoSave() {
    const textarea = document.getElementById('scratchpad');
    if (!textarea) return;

    let saveTimeout;

    // 1. Wait for pywebview to load, then request previous save file
    window.addEventListener('pywebviewready', async () => {
        try {
            const savedContent = await pywebview.api.load_scratchpad();
            textarea.value = savedContent;
        } catch (err) {
            console.error("Failed to load past session data:", err);
        }
    });

    // 2. Listen to typing actions inside the box
    textarea.addEventListener('input', () => {
        // Clear the previous timer every time a new key is pressed
        clearTimeout(saveTimeout);

        // Wait 800ms after you STOP typing before executing the file save to hard drive
        saveTimeout = setTimeout(async () => {
            try {
                await pywebview.api.save_scratchpad(textarea.value);
                console.log("L.U.N.A. Core: Notes saved successfully.");
            } catch (err) {
                console.error("Auto-save pipeline error:", err);
            }
        }, 800); 
    });
}


function startDashboardClock() {
    const clockElement = document.getElementById('dashboard-clock');
    function updateTime() {
        const now = new Date();
        clockElement.textContent = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
    }
    updateTime();
    setInterval(updateTime, 1000);
}

//calculates the exact SVG to animate the glowing data arcs to make it look cool
// Stores the last 40 CPU readings for the live scrolling waveform
const cpuHistory = new Array(40).fill(0);

window.updateHardwareMetrics = function(cpu, ram, battery) {
    const circumference = 276.46; // 2 * Math.PI * 44
    const cpuNum = Math.max(0, Math.min(100, Number(cpu) || 0));
    const ramNum = Math.max(0, Math.min(100, Number(ram) || 0));

    // 1. Update Multi-Ring Reactor Gauges
    function setReactorArc(arcId, textId, percent) {
        const arc = document.getElementById(arcId);
        const label = document.getElementById(textId);
        if (arc) {
            arc.style.strokeDashoffset = circumference - (percent / 100) * circumference;
        }
        if (label) {
            label.textContent = `${Math.round(percent)}%`;
        }
    }

    setReactorArc('cpu-arc', 'cpu-load', cpuNum);
    setReactorArc('ram-arc', 'ram-usage', ramNum);

    // 2. Update Live Scrolling CPU Waveform Graph
    cpuHistory.push(cpuNum);
    if (cpuHistory.length > 40) cpuHistory.shift();

    const peakEl = document.getElementById('wave-peak');
    if (peakEl) peakEl.textContent = `PEAK: ${Math.round(Math.max(...cpuHistory))}%`;

    const canvas = document.getElementById('cpu-waveform');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        const w = canvas.width;
        const h = canvas.height;
        ctx.clearRect(0, 0, w, h);

        // Draw subtle horizontal baseline
        ctx.strokeStyle = 'rgba(148, 143, 176, 0.2)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, h / 2);
        ctx.lineTo(w, h / 2);
        ctx.stroke();

        // Draw glowing lilac CPU waveform line
        ctx.strokeStyle = '#d3c4e3';
        ctx.lineWidth = 1.8;
        ctx.shadowColor = '#fdf3ff';
        ctx.shadowBlur = 6;
        ctx.beginPath();

        const step = w / (cpuHistory.length - 1);
        cpuHistory.forEach((val, idx) => {
            const x = idx * step;
            const y = h - (val / 100) * (h - 6) - 3;
            if (idx === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        });
        ctx.stroke();
        ctx.shadowBlur = 0;
    }

    // 3. Update Segmented Power / Battery Meter
    const batEl = document.getElementById('bat-level');
    const segments = document.querySelectorAll('#bat-segments .seg-block');
    let batPercent = 100;

    if (battery === "100" && !navigator.battery) {
        if (batEl) batEl.textContent = "A/C ONLINE";
        batPercent = 100;
    } else {
        batPercent = Math.max(0, Math.min(100, Number(battery) || 0));
        if (batEl) batEl.textContent = `${batPercent}%`;
    }

    const activeCount = Math.round((batPercent / 100) * segments.length);
    segments.forEach((seg, idx) => {
        if (idx < activeCount) seg.classList.add('active');
        else seg.classList.remove('active');
    });
}



function initializeTerminalInput() {
    const inputBox = document.getElementById('terminal-input-box');
    const terminalFeed = document.getElementById('terminal-feed');
    if (!inputBox || !terminalFeed) return;

    async function sendCommandToPython(rawText) {
        const timeNow = new Date().toTimeString().split(' ')[0];
        try {
            // Secure asynchronous promise call to our Python app.py dispatcher
            const response = await window.pywebview.api.execute_ui_command(rawText);

            //apply widget visibility if a pin/hide command ran
            if (response.widgets) {
                applyWidgetVisibility(response.widgets);
            }

            const logColor = response.status === 'success' ? '#ffffff' : '#948fb0';
            terminalFeed.innerHTML += `<br><span style="color: var(--text-frosted-lilac);">[${timeNow}] Luna:</span> <span style="color: ${logColor};">${response.msg}</span>`;
        } catch (err) {
            terminalFeed.innerHTML += `<br><span style="color: #ff0055;">[System Error]:</span> Python function exception: ${err.message}`;
        }
        terminalFeed.scrollTop = terminalFeed.scrollHeight;
    }

    inputBox.addEventListener('keydown', async (event) => {
        if (event.key === 'Enter') {
            const rawText = inputBox.value.trim();
            if (!rawText) return;

            inputBox.value = ''; // Clear box
            const timeNow = new Date().toTimeString().split(' ')[0];
            
            // Print user command to UI terminal
            terminalFeed.innerHTML += `<br><span style="color: #7a768f;">[${timeNow}] User:</span> ${rawText}`;
            terminalFeed.scrollTop = terminalFeed.scrollHeight;

            // THE BRIDGE SAFETY CHECK: Verify that the framework API object exists before calling it
            if (window.pywebview && window.pywebview.api) {
                await sendCommandToPython(rawText);
            } else {
                window.addEventListener('pywebviewready', async () => {
                    await sendCommandToPython(rawText);
                }, { once: true }); // Triggers exactly once when the layer goes live
            }
            terminalFeed.scrollTop = terminalFeed.scrollHeight;
        }
    });
}

function applyWidgetVisibility(widgets) {
    if (!widgets) return;

    const widgetMap = {
        "monitor": "widget-tl",
        "clock": "widget-tr",
        "scratchpad": "widget-bl",
        "terminal": "widget-br"
    };

    for (const [name, elementId] of Object.entries(widgetMap)) {
        const card = document.getElementById(elementId);
        if (card && typeof widgets[name] === "boolean") {
            if (widgets[name]) {
                card.classList.remove("widget-hidden");
            } else {
                card.classList.add("widget-hidden");
            }
        }
    }
}

