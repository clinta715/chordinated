const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');

module.exports = (env, argv) => {
  const isProduction = argv.mode === 'production';
  const isDevelopment = argv.mode === 'development';

  return {
    // Entry point
    entry: './src/index.js',

    // Output configuration
    output: {
      path: path.resolve(__dirname, 'dist'),
      filename: isProduction ? 'js/[name].[contenthash].js' : 'js/[name].js',
      chunkFilename: isProduction ? 'js/[name].[contenthash].chunk.js' : 'js/[name].chunk.js',
      publicPath: '/',
      clean: true,
    },

    // Module resolution
    resolve: {
      extensions: ['.js', '.jsx', '.json'],
      alias: {
        '@': path.resolve(__dirname, 'src'),
        '@components': path.resolve(__dirname, 'src/components'),
        '@services': path.resolve(__dirname, 'src/services'),
        '@config': path.resolve(__dirname, 'src/config'),
        '@utils': path.resolve(__dirname, 'src/utils'),
        '@styles': path.resolve(__dirname, 'src/styles'),
      },
    },

    // Module rules
    module: {
      rules: [
        // JavaScript/JSX files
        {
          test: /\.(js|jsx)$/,
          exclude: /node_modules/,
          use: {
            loader: 'babel-loader',
            options: {
              presets: [
                ['@babel/preset-env', {
                  targets: {
                    browsers: ['last 2 versions', 'not dead', 'not < 2%']
                  },
                  modules: false,
                }],
                ['@babel/preset-react', {
                  runtime: 'automatic'
                }],
              ],
              plugins: [
                '@babel/plugin-transform-runtime',
                ['@babel/plugin-transform-class-properties', { loose: true }],
                ['@babel/plugin-transform-private-methods', { loose: true }],
                ['@babel/plugin-transform-private-property-in-object', { loose: true }],
              ],
            },
          },
        },

        // CSS files
        {
          test: /\.css$/,
          use: [
            'style-loader',
            {
              loader: 'css-loader',
              options: {
                modules: false, // We want global CSS
                sourceMap: isDevelopment,
              },
            },
          ],
        },

        // CSS Modules (for component-specific styles)
        {
          test: /\.module\.css$/,
          use: [
            'style-loader',
            {
              loader: 'css-loader',
              options: {
                modules: {
                  localIdentName: isProduction ? '[hash:base64]' : '[local]__[hash:base64:5]',
                },
                sourceMap: isDevelopment,
              },
            },
          ],
        },

        // Image files
        {
          test: /\.(png|jpg|jpeg|gif|svg|ico|webp)$/,
          type: 'asset/resource',
          generator: {
            filename: 'images/[name].[hash][ext]',
          },
        },

        // Font files
        {
          test: /\.(woff|woff2|eot|ttf|otf)$/,
          type: 'asset/resource',
          generator: {
            filename: 'fonts/[name].[hash][ext]',
          },
        },

        // Audio files
        {
          test: /\.(mp3|wav|ogg|m4a)$/,
          type: 'asset/resource',
          generator: {
            filename: 'audio/[name].[hash][ext]',
          },
        },

        // Data files
        {
          test: /\.(json|json5)$/,
          type: 'asset/resource',
          exclude: /node_modules/,
          generator: {
            filename: 'data/[name].[hash][ext]',
          },
        },
      ],
    },

    // Optimization
    optimization: {
      splitChunks: {
        chunks: 'all',
        cacheGroups: {
          vendor: {
            test: /[\\/]node_modules[\\/]/,
            name: 'vendors',
            chunks: 'all',
            priority: 10,
          },
          mui: {
            test: /[\\/]node_modules[\\/]@mui[\\/]/,
            name: 'mui',
            chunks: 'all',
            priority: 20,
          },
          d3: {
            test: /[\\/]node_modules[\\/]d3[\\/]/,
            name: 'd3',
            chunks: 'all',
            priority: 20,
          },
        },
      },
      runtimeChunk: {
        name: 'runtime',
      },
      minimize: isProduction,
      minimizer: isProduction ? [
        new (require('terser-webpack-plugin'))({
          terserOptions: {
            compress: {
              drop_console: true,
              drop_debugger: true,
            },
          },
        }),
      ] : [],
    },

    // Plugins
    plugins: [
      // HTML template
      new HtmlWebpackPlugin({
        template: './index.html',
        filename: 'index.html',
        title: 'ChordMaster GUI',
        meta: {
          description: 'Advanced chord progression analysis and generation',
          viewport: 'width=device-width, initial-scale=1, shrink-to-fit=no',
          'theme-color': '#1976d2',
        },
        minify: isProduction ? {
          removeComments: true,
          collapseWhitespace: true,
          removeRedundantAttributes: true,
          useShortDoctype: true,
          removeEmptyAttributes: true,
          removeStyleLinkTypeAttributes: true,
          keepClosingSlash: true,
          minifyJS: true,
          minifyCSS: true,
          minifyURLs: true,
        } : false,
      }),

      // Environment variables
      new (require('webpack').DefinePlugin)({
        'process.env.NODE_ENV': JSON.stringify(argv.mode),
        'process.env.REACT_APP_API_BASE_URL': JSON.stringify(
          process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api'
        ),
        'process.env.REACT_APP_VERSION': JSON.stringify(
          require('./package.json').version
        ),
      }),

      // Development plugins
      ...(isDevelopment ? [
        new (require('webpack').HotModuleReplacementPlugin)(),
      ] : []),
    ],

    // Development server
    devServer: {
      static: {
        directory: path.join(__dirname, 'public'),
      },
      compress: true,
      port: 3000,
      hot: true,
      open: true,
      historyApiFallback: true,
      // Remove proxy for now to avoid connection errors
      // proxy: {
      //   '/api': {
      //     target: 'http://localhost:8000',
      //     changeOrigin: true,
      //     secure: false,
      //   },
      //   '/health': {
      //     target: 'http://localhost:8000',
      //     changeOrigin: true,
      //     secure: false,
      //   },
      // },
      client: {
        overlay: {
          errors: true,
          warnings: false,
        },
      },
      devMiddleware: {
        writeToDisk: false,
      },
    },

    // Source maps
    devtool: isProduction ? 'source-map' : 'eval-source-map',

    // Performance hints
    performance: {
      hints: isProduction ? 'warning' : false,
      maxEntrypointSize: 512000,
      maxAssetSize: 512000,
    },

    // Stats output
    stats: {
      colors: true,
      hash: false,
      version: false,
      timings: true,
      assets: true,
      chunks: false,
      modules: false,
      reasons: false,
      children: false,
      source: false,
      errors: true,
      errorDetails: true,
      warnings: true,
      publicPath: false,
    },

    // Target
    target: ['web', 'es5'],

    // Node.js polyfills
    resolve: {
      fallback: {
        fs: false,
        path: false,
        crypto: false,
        stream: false,
        buffer: false,
        util: false,
        querystring: false,
        url: false,
        zlib: false,
        http: false,
        https: false,
        assert: false,
        os: false,
      },
    },
  };
};