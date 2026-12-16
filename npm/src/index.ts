#!/usr/bin/env node
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js'

async function main() {
  const url = new URL(process.env.FBETTER_MCP_URL ?? 'https://www.fbetter.tech/mcp')
  const local = url.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname)
  if (url.username || url.password || (url.protocol !== 'https:' && !local)) {
    throw new Error('Expected HTTPS or loopback HTTP')
  }

  const remote = new StreamableHTTPClientTransport(url)
  const stdio = new StdioServerTransport()
  let initId: string | number | undefined
  let stopping = false

  async function stop(failed = false) {
    if (stopping) return
    stopping = true
    if (failed) {
      console.error('Fbetter MCP connection failed. Check the server and network.')
      process.exitCode = 1
    }
    const timeout = setTimeout(() => process.exit(process.exitCode ?? 0), 2500)
    timeout.unref()
    await stdio.close()
    if (remote.sessionId) await remote.terminateSession().catch(() => {})
    await remote.close()
  }

  // Forward the original handshake so the host sees the server's current capabilities.
  stdio.onmessage = message => {
    if ('method' in message && message.method === 'initialize' && 'id' in message) {
      initId = message.id
    }
    void remote.send(message).catch(() => stop(true))
  }
  remote.onmessage = message => {
    if ('result' in message && message.id === initId && typeof message.result.protocolVersion === 'string') {
      remote.setProtocolVersion(message.result.protocolVersion)
      initId = undefined
    }
    void stdio.send(message).catch(() => stop(true))
  }
  stdio.onerror = () => void stop(true)
  remote.onerror = () => void stop(true)
  process.stdin.once('end', () => void stop())
  for (const signal of ['SIGINT', 'SIGTERM'] as const) process.once(signal, () => void stop())
  await remote.start()
  await stdio.start()
}

main().catch(() => {
  console.error('Unable to start Fbetter MCP. Check FBETTER_MCP_URL.')
  process.exitCode = 1
})
