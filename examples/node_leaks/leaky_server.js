/**
 * Tiny intentionally leaky Node app for GCIP demo.
 *
 * Leak pattern:
 * - Every 250ms we append objects containing 8KB buffers into a global array.
 * - The global array is never cleared, so retained objects grow over time.
 *
 * Run with:
 *   node --inspect=9229 examples/node_leaks/leaky_server.js
 */

const LEAK = [];
let tick = 0;

function allocateLeakChunk() {
  const chunk = [];
  for (let i = 0; i < 60; i += 1) {
    chunk.push({
      tick,
      tag: `ctx-${tick}-${i}`,
      payload: Buffer.alloc(8 * 1024, "x"),
      createdAt: Date.now(),
    });
  }
  LEAK.push(chunk);
  tick += 1;
}

setInterval(allocateLeakChunk, 250);

setInterval(() => {
  const totalContexts = LEAK.reduce((acc, item) => acc + item.length, 0);
  process.stdout.write(
    `[leaky_server] ticks=${tick} retained_contexts=${totalContexts}\n`
  );
}, 2000);

process.stdout.write(
  "[leaky_server] Running. Attach inspector and capture snapshots.\n"
);
