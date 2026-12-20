const modules = process.argv[2]
const path = require('path')
const bundler = require(path.join(modules,'esbuild'))
bundler.buildSync({entryPoints:[path.join(__dirname,'app.js')],bundle:true,platform:'browser',minify:true,
 nodePaths:[modules],format:'iife',charset:'utf8',legalComments:'inline',outfile:process.argv[3],target:'es2021'})

