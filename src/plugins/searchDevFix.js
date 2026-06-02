const path = require('path');

/**
 * Replace the plugin's searchByWorker in development so search works under `npm start`.
 * Production builds keep the original web-worker implementation.
 */
function searchDevFix() {
  return {
    name: 'search-dev-fix',
    configureWebpack(_config, isServer, {isDev}) {
      if (!isDev || isServer) {
        return undefined;
      }
      return {
        resolve: {
          alias: {
            [require.resolve(
              '@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker.js',
            )]: path.resolve(__dirname, '../theme/searchByWorker.dev.js'),
          },
        },
      };
    },
  };
}

module.exports = searchDevFix;
