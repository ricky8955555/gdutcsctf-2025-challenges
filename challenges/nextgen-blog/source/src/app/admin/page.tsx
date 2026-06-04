import { promises as fs } from 'fs';
import { connection } from 'next/server'

export default async function Admin() {
  await connection();

  const flag = await fs.readFile("/flag", "ascii");

  return (
    <div>
      <h1 className="text-center mb-3">Unpublished Articles</h1>
      <div className="border-bottom border-secondary px-2 px-md-5 mb-5 pb-2">
        <a className="fs-2 link-secondary link-offset-2 link-underline-opacity-25 link-underline-opacity-100-hover" href="#">Flag</a>
        <p className="fs-5 my-1">Author: Phrinky</p>
        <p>Your flag is: {flag}</p>
      </div>
    </div>
  );
}
