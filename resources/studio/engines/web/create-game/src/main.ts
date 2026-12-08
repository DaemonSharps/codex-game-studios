import config from '../data/config.json';
import { move, type Direction, type Position } from './game';
import './style.css';

const canvas = document.querySelector<HTMLCanvasElement>('#game');
const status = document.querySelector<HTMLParagraphElement>('#status');
if (!canvas || !status) throw new Error('Game canvas or status element is missing.');
const context = canvas.getContext('2d');
if (!context) throw new Error('This browser does not support a 2D canvas.');

const width = config.field.width;
const height = config.field.height;
canvas.width = width;
canvas.height = height;
let light: Position = { ...config.initialLight };
let guidedShips = 0;
let boat = config.boats[0];
const directions: Record<string, Direction> = {
  ArrowLeft: { x: -1, y: 0 }, ArrowRight: { x: 1, y: 0 },
  ArrowUp: { x: 0, y: -1 }, ArrowDown: { x: 0, y: 1 },
};

function drawBoat(x: number, y: number): void {
  context!.fillStyle = '#d8edf2';
  context!.beginPath();
  context!.moveTo(x - 15, y - 5);
  context!.lineTo(x + 16, y - 5);
  context!.lineTo(x + 9, y + 7);
  context!.lineTo(x - 10, y + 7);
  context!.closePath();
  context!.fill();
}

function draw(): void {
  context!.fillStyle = '#071a2b';
  context!.fillRect(0, 0, width, height);
  context!.fillStyle = '#123c55';
  context!.fillRect(0, config.field.waterline, width, height - config.field.waterline);
  context!.fillStyle = 'rgba(255, 219, 141, 0.18)';
  context!.beginPath();
  context!.moveTo(config.lighthouse.x, config.lighthouse.top + 10);
  context!.lineTo(light.x + 38, light.y + 16);
  context!.lineTo(light.x - 38, light.y + 16);
  context!.closePath();
  context!.fill();
  context!.fillStyle = '#e8f2f5';
  context!.fillRect(config.lighthouse.x - 18, config.lighthouse.top, 36, 90);
  context!.fillStyle = '#d25d4d';
  context!.fillRect(config.lighthouse.x - 18, config.lighthouse.top, 36, 12);
  drawBoat(boat.x, boat.y);
  context!.fillStyle = '#ffdb8d';
  context!.beginPath();
  context!.arc(light.x, light.y, 10, 0, Math.PI * 2);
  context!.fill();
  status!.textContent = `Guided ships: ${guidedShips}. Light: ${light.x}, ${light.y}. Guide the boat with arrow keys.`;
}

addEventListener('keydown', (event) => {
  const direction = directions[event.code];
  if (!direction) return;
  event.preventDefault();
  light = move(light, direction, config.moveStep, width - 10, height - 10);
  if (Math.abs(light.x - boat.x) <= config.guideRadius && Math.abs(light.y - boat.y) <= config.guideRadius) {
    guidedShips += 1;
    boat = config.boats[guidedShips % config.boats.length];
  }
  draw();
});
draw();