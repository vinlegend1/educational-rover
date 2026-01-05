/**
 * @license
 * Copyright 2023 Google LLC
 * SPDX-License-Identifier: Apache-2.0
 */

import * as Blockly from 'blockly';
import {blocks} from './blocks/motors';
import {forBlock} from './generators/python';
import {pythonGenerator} from 'blockly/python';
import {save, load} from './serialization';
import {toolbox} from './toolbox';
import './index.css';

// Register the blocks and generator with Blockly
Blockly.common.defineBlocks(blocks);
Object.assign(pythonGenerator.forBlock, forBlock);

// Set up UI elements and inject Blockly
const codeDiv = document.getElementById('generatedCode')?.firstChild;
const outputDiv = document.getElementById('output');
const blocklyDiv = document.getElementById('blocklyDiv');
const runButton = document.getElementById('runButton') as HTMLButtonElement;
const stopButton = document.getElementById('stopButton') as HTMLButtonElement;
const statusText = document.getElementById('statusText') as HTMLElement;

// --- UI STATE HELPER ---
const setUiRunning = (isRunning: boolean) => {
  runButton.disabled = isRunning;
  stopButton.disabled = !isRunning;
  statusText.innerText = isRunning ? 'RUNNING...' : 'Ready';
  statusText.style.color = isRunning ? 'red' : 'green';
};

// --- RUN LOGIC ---
runButton.addEventListener('click', async () => {
  // 1. Generate Python code
  const code = pythonGenerator.workspaceToCode(ws);
  console.log('Generated Code:\n', code);

  setUiRunning(true);

  try {
    const response = await fetch('http://localhost:5000/run_code', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: code }),
    });

    if (response.ok) {
      console.log('Execution started successfully');
    }
  } catch (err) {
    console.error('Failed to connect to Flask:', err);
    alert('Backend server not found!');
    setUiRunning(false);
  }
});

// --- STOP LOGIC ---
stopButton.addEventListener('click', async () => {
  try {
    await fetch('http://localhost:5000/stop', { method: 'POST' });
    setUiRunning(false);
  } catch (err) {
    console.error('Failed to stop:', err);
  }
});

if (!blocklyDiv) {
  throw new Error(`div with id 'blocklyDiv' not found`);
}
const ws = Blockly.inject(blocklyDiv, {toolbox});

if (ws) {
  // Load the initial state from storage and run the code.
  load(ws);

  // Every time the workspace changes state, save the changes to storage.
  ws.addChangeListener((e: Blockly.Events.Abstract) => {
    // UI events are things like scrolling, zooming, etc.
    // No need to save after one of these.
    if (e.isUiEvent) return;
    save(ws);
  });

  // Whenever the workspace changes meaningfully, run the code again.
  ws.addChangeListener((e: Blockly.Events.Abstract) => {
    // Don't run the code when the workspace finishes loading; we're
    // already running it once when the application starts.
    // Don't run the code during drags; we might have invalid state.
    if (
      e.isUiEvent ||
      e.type == Blockly.Events.FINISHED_LOADING ||
      ws.isDragging()
    ) {
      return;
    }
  });
}
