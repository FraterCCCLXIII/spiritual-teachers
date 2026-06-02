// @ts-check
const {themes: prismThemes} = require('prism-react-renderer');
/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Spiritual Teachers',
  tagline: 'A comprehensive database of spiritual teachers across traditions',
  favicon: 'img/favicon.svg',

  url: 'https://example.com',
  baseUrl: '/',

  onBrokenLinks: 'warn',
  onBrokenMarkdownLinks: 'warn',

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  plugins: [
    require.resolve('./src/plugins/searchDevFix'),
    [
      require.resolve('@easyops-cn/docusaurus-search-local'),
      {
        hashed: true,
        language: ['en'],
        highlightSearchTermsOnTargetPage: true,
        explicitSearchResultPath: true,
        docsRouteBasePath: '/',
        indexDocs: true,
        searchBarShortcut: true,
        searchBarShortcutHint: true,
      },
    ],
  ],

  presets: [
    [
      '@docusaurus/preset-classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          path: '.',
          routeBasePath: '/',
          sidebarPath: './sidebars.js',
          editUrl: undefined,
          exclude: [
            'scripts/**',
            'node_modules/**',
            'src/**',
            'static/**',
            'build/**',
            '.docusaurus/**',
            'README.md',
            'package.json',
            'package-lock.json',
          ],
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      docs: {
        sidebar: {
          hideable: true,
          autoCollapseCategories: true,
        },
      },
      navbar: {
        title: 'Spiritual Teachers',
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'teachersSidebar',
            position: 'left',
            label: 'Browse',
          },
          {
            type: 'doc',
            docId: 'index',
            position: 'left',
            label: 'Index',
          },
          {
            type: 'doc',
            docId: 'TAXONOMY',
            position: 'left',
            label: 'Taxonomy',
          },
          {
            type: 'search',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'light',
        links: [
          {
            title: 'Browse',
            items: [
              {label: 'Master Index', to: '/'},
              {label: 'Contemporary Nondual', to: '/contemporary-nondual-index'},
              {label: 'Zen & Chan', to: '/buddhist--zen-index'},
              {label: 'Advaita Vedanta', to: '/advaita-vedanta-index'},
              {label: 'New Age', to: '/new-age-index'},
              {label: 'Spiritual Influencers', to: '/spiritual-influencers-index'},
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Spiritual Teachers Database.`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
      },
    }),
};

module.exports = config;
