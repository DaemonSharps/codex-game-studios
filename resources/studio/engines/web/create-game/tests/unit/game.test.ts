import { describe, expect, it } from 'vitest';
import { move } from '../../src/game';

describe('game movement', () => {
  it('moves the beacon to the requested point', () => {
    expect(move({ x: 10, y: 10 }, { x: 1, y: -1 }, 4, 100, 100)).toEqual({ x: 14, y: 6 });
  });

  it('keeps the beacon inside the field', () => {
    expect(move({ x: 99, y: 0 }, { x: 1, y: -1 }, 5, 100, 100)).toEqual({ x: 100, y: 0 });
  });
});