import { HEADER } from "../definitions/urls"


// Posts `bodyData` as JSON and logs a failed request, for requests whose response the caller does not need.
export const postJson = (url: string, bodyData: object): void =>
{
    fetch(url, { method: "POST", headers: HEADER, body: JSON.stringify(bodyData) })
    .then(response =>
    {
        if (!response.ok)
        {
            throw new Error(`Request failed with status ${response.status}`)
        }
    })
    .catch(error => console.error(error))
}
