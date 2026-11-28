import { useSetRecoilState } from "recoil"
import { SUGGEST_SUMMARY_URL } from "../definitions/urls"
import { summaryTextState } from "../atoms/summary"
import { isLoadingSummaryPlainTextState } from "../atoms/loadings"
import { streamJsonLines } from "../utils/streamJsonLines"


const useFetchSummaryPlainText = () =>
{
    const setIsLoadingSummaryPlainText = useSetRecoilState(isLoadingSummaryPlainTextState)
    const setSummaryText = useSetRecoilState(summaryTextState)


    const fetchSummaryPlainText = (bodyDataJSON : string) =>
    {
        setIsLoadingSummaryPlainText(true)

        streamJsonLines<{ summary: string }>(SUGGEST_SUMMARY_URL, bodyDataJSON, parsedData => setSummaryText(parsedData["summary"]))
        .catch(error =>
        {
            console.error(error)
            alert("Error: request failed")
        })
        .finally(() => setIsLoadingSummaryPlainText(false))
    }

    return { fetchSummaryPlainText }
}

export default useFetchSummaryPlainText
