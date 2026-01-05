/**
 * @license
 * Copyright 2023 Google LLC
 * SPDX-License-Identifier: Apache-2.0
 */

import * as Blockly from 'blockly/core';

// Create a custom block called 'add_text' that adds
// text to the output div on the sample app.
// This is just an example and you should replace this with your
// own custom blocks.
const roverMove = {
  type: 'rover_move',
  message0: 'Move at speed %1 for %2 seconds',
  args0: [
    { type: 'input_value', name: 'SPEED', check: 'Number' },
    { type: 'input_value', name: 'TIME', check: 'Number' }
  ],
  previousStatement: null,
  nextStatement: null,
  colour: 230
};

const roverArm = {
  type: 'rover_arm',
  message0: 'ARM ROVER',
  previousStatement: null,
  nextStatement: null,
  colour: 0,
  tooltip: 'Enables the motors. Use with caution!',
  helpUrl: '',
};

const roverDisarm = {
  type: 'rover_disarm',
  message0: 'DISARM ROVER',
  previousStatement: null,
  nextStatement: null,
  colour: 0,
  tooltip: 'Disables the motors immediately.',
  helpUrl: '',
};

// Create the block definitions for the JSON-only blocks.
// This does not register their definitions with Blockly.
// This file has no side effects!
export const blocks = Blockly.common.createBlockDefinitionsFromJsonArray([
  roverMove,
  roverArm,
  roverDisarm
]);
