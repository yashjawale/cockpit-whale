/*
 * SPDX-License-Identifier: LGPL-2.1-or-later
 *
 * Python helper scripts are bundled as text by esbuild (see build.js).
 */
declare module "*.py" {
    const content: string;
    export default content;
}
