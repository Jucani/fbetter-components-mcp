// Preloaded by the offline Node test process only.
const send = globalThis.fetch
globalThis.fetch = (input, options) => {
  if (String(input) !== 'https://www.fbetter.tech/mcp') throw new Error('Unexpected MCP endpoint')
  return send(process.env.TEST_FIXTURE, options)
}
