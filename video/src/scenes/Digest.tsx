import type {FC} from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, snap, useT} from '../anim';
import {Beam} from '../components/Beam';
import {Stamp} from '../components/Stamp';
import {Terminal} from '../components/Terminal';
import {Window} from '../components/Window';
import {theme} from '../theme';

const GRAPH_W = 1040;
const GRAPH_H = 347;
const GRAPH_ORIGIN = {x: 720 + 2 + 28, y: 120 + 2 + 52 + 1 + 28};

type GraphNode = {
  id: string;
  label: string;
  x: number;
  y: number;
  w: number;
  at: number;
  kind: 'system' | 'meta';
};

const NODES: GraphNode[] = [
  {id: 'auth', label: '[[Auth]]', x: 240, y: 68, w: 210, at: 2.6, kind: 'system'},
  {id: 'api', label: '[[Api]]', x: 240, y: 174, w: 210, at: 3.2, kind: 'system'},
  {id: 'db', label: '[[Database]]', x: 240, y: 280, w: 250, at: 3.8, kind: 'system'},
  {id: 'dec', label: '[[DEC-020]]', x: 760, y: 112, w: 240, at: 4.6, kind: 'meta'},
  {id: 'm6', label: '[[M6]]', x: 760, y: 238, w: 180, at: 4.6, kind: 'meta'},
];

const EDGES: [string, string, number][] = [
  ['auth', 'api', 3.4],
  ['api', 'db', 4.0],
  ['auth', 'dec', 4.6],
  ['api', 'dec', 4.6],
  ['db', 'm6', 4.7],
  ['dec', 'm6', 4.8],
];

const nodeById = (id: string) => NODES.find((n) => n.id === id)!;

export const Digest: FC = () => {
  const {t} = useT();
  const systemNodes = NODES.filter((n) => n.kind === 'system');

  return (
    <AbsoluteFill>
      <Terminal
        title="Claude Code"
        glyph="cli"
        x={110}
        y={120}
        w={560}
        h={640}
        lines={[
          {at: 0.4, text: 'kickoff digest', kind: 'cmd'},
          {at: 1.4, text: 'Scanning src/auth, src/api, src/db…', kind: 'out'},
          {at: 4.5, text: 'Approved 3 systems → brain/systems/', kind: 'ok'},
        ]}
      />
      <Window title="Obsidian Graph · brain/systems/" glyph="graph" x={720} y={120} w={1100} h={460}>
        <svg width={GRAPH_W} height={GRAPH_H} viewBox={`0 0 ${GRAPH_W} ${GRAPH_H}`} style={{display: 'block'}}>
          {EDGES.map(([fromId, toId, at]) => {
            const a = nodeById(fromId);
            const b = nodeById(toId);
            const p = snap(t, at, 0.42);
            const fade = ease(t, at, 0.2);
            if (fade <= 0) return null;
            return (
              <line
                key={`${fromId}-${toId}`}
                x1={a.x}
                y1={a.y}
                x2={b.x}
                y2={b.y}
                stroke={theme.crimsonSoft}
                strokeWidth={2}
                strokeDasharray="6 6"
                opacity={0.48 * fade * p}
              />
            );
          })}
          {NODES.map((node) => {
            const p = snap(t, node.at, 0.4);
            const fade = ease(t, node.at, 0.16);
            const h = 58;
            const x = node.x - node.w / 2;
            const y = node.y - h / 2;
            const isSys = node.kind === 'system';
            return (
              <g
                key={node.id}
                opacity={fade}
                transform={`translate(${node.x}, ${node.y}) scale(${0.92 + 0.08 * p}) translate(${-node.x}, ${-node.y})`}
              >
                <rect
                  x={x}
                  y={y}
                  width={node.w}
                  height={h}
                  rx={14}
                  fill={isSys ? '#25141b' : theme.panelElevated}
                  stroke={isSys ? theme.crimson : theme.crimsonSoft}
                  strokeWidth={2}
                />
                <text
                  x={node.x}
                  y={node.y + 8}
                  textAnchor="middle"
                  fill={isSys ? theme.text : theme.rose}
                  fontFamily={theme.mono}
                  fontSize={24}
                  fontWeight={700}
                >
                  {node.label}
                </text>
              </g>
            );
          })}
        </svg>
      </Window>
      {systemNodes.map((node) => (
        <Beam
          key={node.id}
          from={{x: 670, y: 280}}
          to={{x: GRAPH_ORIGIN.x + node.x - node.w / 2, y: GRAPH_ORIGIN.y + node.y}}
          at={node.at}
          color={theme.crimsonSoft}
        />
      ))}
      <Stamp text="doctor --coverage · 100% mapped ✓" at={6.4} x={720} y={606} w={1100} />
    </AbsoluteFill>
  );
};
