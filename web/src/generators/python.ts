import * as Blockly from 'blockly/core';
import {pythonGenerator, Order} from 'blockly/python';

export const forBlock = Object.create(null);

// 1. ARMING GENERATOR
forBlock['rover_arm'] = function(block: Blockly.Block) {
  return 'arm_rover()\n';
};

// 2. DISARMING GENERATOR
forBlock['rover_disarm'] = function(block: Blockly.Block) {
  return 'disarm_rover()\n';
};

// 3. MOVING FORWARD GENERATOR
forBlock['rover_move'] = function(
  block: Blockly.Block, 
  generator: any // or use PythonGenerator type if available
) {
  // Fix for TS2339: Use 'Order.ATOMIC' instead of 'pythonGenerator.ORDER_ATOMIC'
  const speed = generator.valueToCode(block, 'SPEED', Order.ATOMIC) || '1500';
  const duration = generator.valueToCode(block, 'TIME', Order.ATOMIC) || '2';
  
  return `move_rover_timed(${speed}, 1500, ${duration})\n`;
};
