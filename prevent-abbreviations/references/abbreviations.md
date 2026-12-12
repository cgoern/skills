# Abbreviation tiers

The tiers combine every entry in the replacement list of `eslint-plugin-unicorn` v80.0.0 with additions for general software work. The tier of each entry is an editorial decision, not a decision of the unicorn project.

`scripts/check-abbreviations.py` reads the tables in this file. Keep each short form in the first column in backticks. In Tier 3, the checker shows the "Write" column as the suggestion. In Tier 2, it shows the "Allowed where" column. Entries with more than one word, such as `stdDev`, match that word sequence in any naming style.

## Tier 1: Always allowed

| Short form                   | Full term                                                                  |
| ---------------------------- | -------------------------------------------------------------------------- |
| `id`                         | identifier                                                                 |
| `url`, `uri`                 | uniform resource locator / identifier                                      |
| `api`                        | application programming interface                                          |
| `http`, `https`              | hypertext transfer protocol                                                |
| `html`, `css`, `dom`         | hypertext markup language, cascading style sheets, document object model   |
| `json`, `xml`, `yaml`, `csv` | data formats                                                               |
| `sql`                        | structured query language                                                  |
| `ui`, `ux`                   | user interface, user experience                                            |
| `io`                         | input/output                                                               |
| `cli`, `sdk`, `cdn`          | command-line interface, software development kit, content delivery network |
| `uuid`, `guid`               | universally / globally unique identifier                                   |
| `jwt`                        | JSON web token                                                             |
| `utc`                        | coordinated universal time                                                 |
| `ip`, `dns`, `tls`, `ssl`    | network protocols                                                          |
| `cpu`, `gpu`, `os`           | central / graphics processing unit, operating system                       |
| `pdf`, `svg`, `png`, `jpg`   | file formats                                                               |
| `utf8`, `ascii`              | character encodings                                                        |
| `seo`                        | search engine optimization                                                 |
| `min`, `max`                 | minimum, maximum                                                           |
| `x`, `y`, `z`                | coordinates                                                                |
| `app`, `apps`                | application(s)                                                             |
| `config`                     | configuration                                                              |
| `i18n`                       | internationalization                                                       |
| `l10n`                       | localization                                                               |
| `a11y`                       | accessibility                                                              |
| `e2e`                        | end-to-end                                                                 |

## Tier 2: Allowed in a defined scope

Outside the scope in the third column, use the full word.

| Short form            | Full term                            | Allowed where                                                              |
| --------------------- | ------------------------------------ | -------------------------------------------------------------------------- |
| `i`, `j`              | index                                | Loop counters in short loops                                               |
| `ctx`                 | context                              | Go, Koa, request-scoped context                                            |
| `req`                 | request                              | HTTP handler parameters                                                    |
| `res`                 | response                             | HTTP handler parameters only. unicorn also reads it as `result`/`resource` |
| `err`                 | error                                | Go idiom, `catch` blocks                                                   |
| `args`                | arguments                            | Function signatures, CLI parsing                                           |
| `param`, `params`     | parameter(s)                         | Function signatures, route parameters                                      |
| `prop`, `props`       | property / properties                | React components                                                           |
| `ref`, `refs`         | reference(s)                         | React refs, Git refs                                                       |
| `env`, `envs`         | environment(s)                       | Environment variables, configuration                                       |
| `dev`, `prod`         | development, production              | Environment names only                                                     |
| `db`                  | database                             | Connection or client objects                                               |
| `repo`                | repository                           | Git context, not the repository pattern                                    |
| `prev`                | previous                             | Reducers, state updaters, iteration                                        |
| `acc`                 | accumulator                          | `reduce()` callbacks                                                       |
| `fn`                  | function                             | Parameters of higher-order functions                                       |
| `opts`                | options                              | Last options-object parameter                                              |
| `src`, `dest`         | source, destination                  | Copy and transform operations, the HTML `src` attribute                    |
| `dir`, `dirs`         | directory / directories              | Filesystem only (unicorn also reads it as `direction`)                     |
| `ext`                 | extension                            | File extensions                                                            |
| `pkg`                 | package                              | Go packages, `package.json` handling                                       |
| `proto`               | prototype / protobuf                 | Protobuf code, low-level JavaScript prototype work                         |
| `buf`                 | buffer                               | Go and Node byte buffers                                                   |
| `dist`, `lib`, `docs` | distribution, library, documentation | Folder names only, not identifiers                                         |

## Tier 3: Always spell out

| Short form            | Write                                                   |
| --------------------- | ------------------------------------------------------- |
| `auth`                | `authentication` / `authorization`                      |
| `e`                   | `error` / `event`                                       |
| `ev`, `evt`           | `event`                                                 |
| `def`                 | `definition` / `define` / `defer` / `deferred`          |
| `rel`                 | `related` / `relationship` / `relative`                 |
| `dst`                 | `destination` / `distribution` / `daylightSavingTime`   |
| `desc`                | `description` / `descending`                            |
| `num`                 | `number` / `count` / `total`                            |
| `cnt`                 | `count`                                                 |
| `arg`                 | `argument`                                              |
| `arr`                 | name the contents                                       |
| `obj`                 | name the contents                                       |
| `str`                 | name the contents                                       |
| `val`                 | `value`, or better, the meaning                         |
| `var`, `vars`         | `variable(s)`                                           |
| `tmp`, `temp`         | `temporary`, or better, the purpose                     |
| `attr`, `attrs`       | `attribute(s)`                                          |
| `btn`                 | `button`                                                |
| `cb`                  | `callback`, or better, the purpose such as `onComplete` |
| `cfg`, `conf`         | `config`                                                |
| `cmd`                 | `command`                                               |
| `cur`, `curr`         | `current`                                               |
| `decl`, `decls`       | `declaration(s)`                                        |
| `dep`, `deps`         | `dependency` / `dependencies`                           |
| `doc`                 | `document`                                              |
| `el`, `elem`, `elems` | `element(s)`                                            |
| `expr`, `exprs`       | `expression(s)`                                         |
| `exts`                | `extensions`                                            |
| `func`                | `function`                                              |
| `ident`, `idents`     | `identifier(s)`                                         |
| `idx`                 | `index`                                                 |
| `len`                 | `length`                                                |
| `mod`                 | `module`                                                |
| `msg`                 | `message`                                               |
| `perf`                | `performance`                                           |
| `ret`, `retval`       | `returnValue`, or better, the meaning                   |
| `sep`                 | `separator`                                             |
| `stdDev`              | `standardDeviation`                                     |
| `stmt`, `stmts`       | `statement(s)`                                          |
| `tbl`                 | `table`                                                 |
| `tit`                 | `title`                                                 |
| `util`, `utils`       | `utility` / `utilities`                                 |
| `ver`                 | `version`                                               |
| `usr`                 | `user`                                                  |
| `pwd`                 | `password`                                              |
| `mgr`                 | `manager`                                               |
| `svc`                 | `service`                                               |
| `impl`                | `implementation`                                        |
| `calc`                | `calculate`                                             |
| `ptr`                 | `pointer`                                               |
