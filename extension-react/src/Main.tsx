import React, { useState, useEffect } from 'react'

import { VideoURL, Article, ArticlesQueryStatus } from './common/types'
import { DataFetchState, QueryOption } from './common/enums'
import { fetchArticles } from './api/api-calls'

import Logo from './components/Logo'
import TypographyTheme from './components/TypographyTheme'
import TreeButton from './components/TreeButton'

import Grid from '@mui/material/Unstable_Grid2'
import Divider from '@mui/material/Divider'
import Link from '@mui/material/Link'
import FormControlLabel from '@mui/material/FormControlLabel'
import FormGroup from '@mui/material/FormGroup'
import Switch from '@mui/material/Switch'
import Articles from './components/Articles'
import { Link as RLink} from "react-router-dom";
import IconButton from '@mui/material/IconButton';
import WbCloudy from '@mui/icons-material/WbCloudy';
import Container from '@mui/material/Container';


//import Page1 from "./Page1";


const Main = () => {
  const [factCheckedArticles, setFactCheckedArticles] = useState<Article[]>([]);
  const [antiSiloingArticles, setAntiSiloingArticles] = useState<Article[]>([]);
  const [dataFetchState, setDataFetchState] = useState<DataFetchState>(DataFetchState.WRONG_PAGE);
  const [isAntiSiloingQueryOption, setIsAntiSiloingQueryOption] = useState<boolean>(false);

  useEffect(() => {
    chrome.storage.local.get('url', (data: VideoURL) => {
      if (!data.url.includes("youtube.com/watch")) {
        setDataFetchState(DataFetchState.WRONG_PAGE);
        return;
      }

      setDataFetchState(DataFetchState.SUCCESSFUL_VIDEO_URL_LOADED);
      if (isAntiSiloingQueryOption) {
        loadArticles(data.url, QueryOption.ANTI_SILOING);
      }
      else {
        loadArticles(data.url, QueryOption.FACT_CHECK);
      }
    })
  }, [isAntiSiloingQueryOption])


  const loadArticles = async (currVideoURL: string, option: QueryOption) => {
    setDataFetchState(DataFetchState.LOADING);

    const videoId = currVideoURL.split("=")[1].substring(0, 11);
    let fetchResult: ArticlesQueryStatus;

    if (option === QueryOption.ANTI_SILOING) {
      fetchResult = await fetchArticles(videoId, QueryOption.ANTI_SILOING);
    }
    else {
      fetchResult = await fetchArticles(videoId, QueryOption.FACT_CHECK);
    }
    console.log(fetchResult);

    setDataFetchState(fetchResult.status)
    if (fetchResult.status == DataFetchState.SUCCESSFUL_DATA_FETCH && fetchResult.articles !== null) {
      if (option === QueryOption.ANTI_SILOING) {
        setAntiSiloingArticles(fetchResult.articles);
      }
      else {
        setFactCheckedArticles(fetchResult.articles);
      }
    }
  }

  const changeQueryOption = () => {
    if (isAntiSiloingQueryOption) {
      setIsAntiSiloingQueryOption(false);
    }
    else {
      setIsAntiSiloingQueryOption(true);
    }
  }


  return (
    <RLink to="./Page1">
          <TreeButton />
    </RLink> 
  )
}

export default Main;
