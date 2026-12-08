/** A point in the game's field, measured in canvas pixels. */
export interface Position {
  x: number;
  y: number;
}

/** A one-key movement direction. Each component is -1, 0, or 1. */
export interface Direction {
  x: number;
  y: number;
}

/** Move a point by one configured step and keep it inside the field bounds. */
export function move(position: Position, direction: Direction, step: number, width: number, height: number): Position {
  return {
    x: Math.max(0, Math.min(width, position.x + direction.x * step)),
    y: Math.max(0, Math.min(height, position.y + direction.y * step)),
  };
}