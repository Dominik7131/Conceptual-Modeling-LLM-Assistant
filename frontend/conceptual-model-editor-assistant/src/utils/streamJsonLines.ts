import { HEADER } from "../definitions/urls"


// Posts `bodyDataJSON` to `url` and calls `onObject` for each JSON object in the streamed response.
// The objects are separated by newlines and a network chunk can end in the middle of an object.
export const streamJsonLines = async <T>(url: string, bodyDataJSON: string, onObject: (object: T) => void): Promise<void> =>
{
    const response = await fetch(url, { method: "POST", headers: HEADER, body: bodyDataJSON })

    if (!response.ok)
    {
        throw new Error(`Request failed with status ${response.status}`)
    }

    if (response.body === null)
    {
        return
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let unparsedText = ""

    const parseCompleteLines = (isStreamFinished: boolean): void =>
    {
        const lines = unparsedText.split("\n")
        unparsedText = isStreamFinished ? "" : lines.pop() ?? ""

        for (const line of lines)
        {
            if (line.trim() !== "")
            {
                onObject(JSON.parse(line))
            }
        }
    }

    while (true)
    {
        const { value, done } = await reader.read()

        if (done)
        {
            unparsedText += decoder.decode()
            parseCompleteLines(true)
            return
        }

        unparsedText += decoder.decode(value, { stream: true })
        parseCompleteLines(false)
    }
}
