// Retry only transient transport failures, including truncated response bodies.
export async function request(url, read, onRetry, send = fetch, wait = ms => new Promise(r => setTimeout(r, ms))) {
  for (let i = 0; ; i++) {
    let transient = true;
    try {
      const response = await send(url);
      if (!response.ok) {
        transient = [408, 429].includes(response.status) || response.status >= 500;
        throw new Error(`HTTP ${response.status} for ${url}`);
      }
      return await read(response);
    } catch (e) {
      if (!transient || i >= 2 || e.name === 'AbortError' || e instanceof SyntaxError) throw e;
      onRetry?.(i + 1);
      await wait(250 * 2 ** i);
    }
  }
}
