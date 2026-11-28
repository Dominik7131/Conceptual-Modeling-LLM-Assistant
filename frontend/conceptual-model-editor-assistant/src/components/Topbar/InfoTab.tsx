import { Typography } from "@mui/material"

const InfoTab: React.FC = (): JSX.Element => {
  return (
    <>
      <Typography>
        If you find any issues please let us know on our{" "}
        <a
          href="https://github.com/Dominik7131/Conceptual-Modeling-LLM-Assistant/issues"
          target="_blank"
          rel="noopener noreferrer"
        >
          GitHub page
        </a>
        .
      </Typography>
    </>
  )
}

export default InfoTab
