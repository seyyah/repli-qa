import { defineConfig, loadEnv } from 'vite';

// Yerelde `npm run dev` ile /api/decide isteğini Vercel fonksiyonunun aynısına yönlendirir.
// Yayında bu eklenti kullanılmaz; Vercel api/decide.js dosyasını kendisi çalıştırır.
function localApi() {
  return {
    name: 'local-api-decide',
    configureServer(server) {
      server.middlewares.use('/api/decide', async (req, res) => {
        const mod = await server.ssrLoadModule('/api/decide.js');
        await mod.default(req, res);
      });
    },
  };
}

export default defineConfig(({ mode }) => {
  // .env içindeki sunucu değişkenleri yalnızca Node tarafına (process.env) aktarılır, istemciye değil.
  const env = loadEnv(mode, process.cwd(), ['GEMINI_', 'ROUTER_']);
  Object.assign(process.env, env);
  return { plugins: [localApi()] };
});
