import express from 'express';
import { fileURLToPath } from 'node:url';
import { archiveFiles, replies, wait } from './catalog.mjs';
import { createRouter } from './router.mjs';

const app = express();
const route = createRouter();
app.disable('x-powered-by');
app.enable('case sensitive routing');
app.enable('strict routing');

app.get([...archiveFiles.keys()], (request, response) => {
  response.sendFile(archiveFiles.get(request.path));
});

app.get('/api/catalog', (_request, response) => response.json({ wait, replies }));

app.post('/api/route', express.json({ limit: '4kb' }), async (request, response) => {
  const query = request.body?.query;
  if (typeof query !== 'string' || query.length > 500) {
    response.status(400).json({ error: 'Soru en fazla 500 karakterlik bir metin olmalı.' });
    return;
  }
  response.json(await route(query));
});

app.use(express.static(fileURLToPath(new URL('../public/', import.meta.url))));
app.use((error, _request, response, next) => {
  if (response.headersSent) return next(error);
  if (error.status === 413) return response.status(413).json({ error: 'İstek gövdesi çok büyük.' });
  if (error.status === 400) return response.status(400).json({ error: 'Geçerli bir JSON gövdesi gönder.' });
  if (error.status === 404) return response.status(404).json({ error: 'Dosya bulunamadı.' });
  return response.status(500).json({ error: 'Uygulama isteği işleyemedi.' });
});

const port = Number(process.env.PORT || 3018);
app.listen(port, '127.0.0.1', () => console.log(`İstaBot http://127.0.0.1:${port}`));
