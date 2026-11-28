/**
 * @jest-environment node
 */
import { streamJsonLines } from "./streamJsonLines"

const URL = "https://backend.test/suggest/items"

// Builds the part of a fetch response that streamJsonLines reads, with one network chunk per item of `chunks`.
const createResponse = (chunks: Uint8Array[], status: number = 200) => {
  let nextChunkIndex = 0

  const read = async () => {
    if (nextChunkIndex === chunks.length) {
      return { value: undefined, done: true }
    }

    return { value: chunks[nextChunkIndex++], done: false }
  }

  return { ok: status >= 200 && status < 300, status, body: { getReader: () => ({ read }) } }
}

const mockFetch = (response: object): jest.Mock => {
  const fetchMock = jest.fn().mockResolvedValue(response)
  global.fetch = fetchMock
  return fetchMock
}

const encode = (text: string): Uint8Array => {
  return new TextEncoder().encode(text)
}

const collectObjects = async (response: object): Promise<object[]> => {
  mockFetch(response)
  const objects: object[] = []

  await streamJsonLines<object>(URL, "{}", (object) => objects.push(object))

  return objects
}

describe("streamJsonLines", () => {
  it("posts the body as JSON to the URL", async () => {
    const fetchMock = mockFetch(createResponse([]))

    await streamJsonLines(URL, '{"userChoice":"classes"}', () => {})

    expect(fetchMock).toHaveBeenCalledWith(URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: '{"userChoice":"classes"}',
    })
  })

  it("calls the callback for each line of the response", async () => {
    const response = createResponse([encode('{"name":"student"}\n{"name":"course"}\n')])

    expect(await collectObjects(response)).toEqual([{ name: "student" }, { name: "course" }])
  })

  it("joins an object that is split between two chunks", async () => {
    const response = createResponse([encode('{"name":"stu'), encode('dent"}\n{"name":'), encode('"course"}\n')])

    expect(await collectObjects(response)).toEqual([{ name: "student" }, { name: "course" }])
  })

  it("joins a character that is split between two chunks", async () => {
    const bytes = encode('{"name":"žák"}\n')
    const indexInsideFirstLetter = bytes.indexOf(0xc5) + 1
    const response = createResponse([bytes.slice(0, indexInsideFirstLetter), bytes.slice(indexInsideFirstLetter)])

    expect(await collectObjects(response)).toEqual([{ name: "žák" }])
  })

  it("parses the last line when it does not end with a newline", async () => {
    const response = createResponse([encode('{"name":"student"}\n\n{"name":"course"}')])

    expect(await collectObjects(response)).toEqual([{ name: "student" }, { name: "course" }])
  })

  it("throws when the request fails", async () => {
    mockFetch(createResponse([], 500))
    const onObject = jest.fn()

    await expect(streamJsonLines(URL, "{}", onObject)).rejects.toThrow("Request failed with status 500")
    expect(onObject).not.toHaveBeenCalled()
  })
})
