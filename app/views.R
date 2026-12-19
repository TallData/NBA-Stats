season_name <- function(y) sprintf("%d–%02d", y, (y + 1) %% 100)
defense <- read.csv("../outputs/defense/ratings.csv", fileEncoding = "UTF-8")
components <- c(events="Steals and blocks", rebounding="Defensive rebounding",
  suppression="Shooting suppression", rim="Rim protection", onoff="Defensive on/off",
  team="Team defense", versatility="Versatility", difficulty="Matchup difficulty")
def_weights <- c(15,10,20,15,20,5,7.5,7.5)
stopifnot(!anyDuplicated(defense[c("season","player_id")]),
          all(abs(as.matrix(defense[names(components)]) %*% (def_weights/100) - defense$tdi) < .00002))

masthead <- function() div(class="mast", div(class="brand", span("TD"), " TallData"),
  div(class="titlebox", h1("NBA Legacy Lab"), p("Regular season   /   1951–52 to 2025–26")))
meters <- function(labels, values, weights) {
  tagList(lapply(seq_along(values), function(i) div(class="meter",
    div(class="pair", span(labels[i], tags$small(sprintf("  ·  %.1f%%", weights[i]))),
        strong(sprintf("%.1f",values[i]))),
    div(class="track",div(style=sprintf("width:%.2f%%",max(0,min(values[i],100))))))))
}
defense_tab <- function() tabPanel("TDI Beta", value="defense",
  div(class="eyebrow","Independent research series   /   Beta 0.1"),
  h2("TallData Defensive Index"),
  p("Eight measures of defense. Compare players within one season. Tracking coverage spans 2017–18 through 2020–21."),
  fluidRow(column(7,
    div(class="filters",selectInput("def_year","Season",rev(sort(unique(defense$season)))),
      selectInput("def_pos","Position",c("All","PG","SG","SF","PF","C"))),
    downloadButton("def_csv","Download filtered ratings"), h3("Top 25 · league ranks"),
    tableOutput("def_table")),
    column(5,div(class="panelbox",selectizeInput("def_player","Defender",NULL),
      uiOutput("def_detail"),p("Component scores are season percentiles. Percentages show index weights. Matchup difficulty and versatility describe assignments.")))),
  p("Coverage requires complete tracking and matchup inputs. Missing seasons remain unrated. TDI does not change Classic."))
defense_server <- function(input, output, session) {
  pool <- reactive({
    req(input$def_year, input$def_pos)
    d <- filter(defense, season == input$def_year)
    if(input$def_pos != "All") d <- filter(d,pos == input$def_pos)
    arrange(d, rank)
  })
  observeEvent(pool(), {
    d <- pool()
    picked <- if(length(input$def_player) && input$def_player %in% d$player_id) input$def_player else d$player_id[1]
    updateSelectizeInput(session,"def_player",choices=setNames(d$player_id,d$player),selected=picked)
  })
  output$def_table <- renderTable({
    head(pool(),25) %>% transmute(Rank=rank, Player=player, Position=pos, TDI=tdi)
  }, digits=2)
  output$def_detail <- renderUI({
    req(input$def_player)
    r <- filter(pool(), player_id==input$def_player)
    req(nrow(r)==1)
    tagList(h3(r$player),div(class="big",sprintf("%.2f",r$tdi)),
      meters(unname(components),unlist(r[names(components)]),def_weights))
  })
  output$def_csv <- downloadHandler(function() paste0("TDI-",input$def_year,".csv"),
    function(file) write.csv(pool(),file,row.names=FALSE))
}
methods_tab <- function() tabPanel("Methods",value="methods",
  h2("How the ratings work"),
  h3("TPVI 2.0 Classic"),
  p("Qualifying seasons require 20 games, 10 minutes per game and valid shooting and tempo data. Each season has its own comparison pool. Filters never change a player’s score."),
  p("Scoring averages two measures of points per tempo-adjusted minute. Half comes from percentile rank and half from 50 plus 20 times the seasonal z-score. Exceptional scoring can exceed 100. The other components use percentiles."),
  p("Scoring 15% · efficiency 22.67% · playmaking 17% · possession 17% · workload 17% · availability 11.33%. Possession adds ball security from 1977–78. Classic uses no player-specific bonuses."),
  h3("TDI Beta"),
  p("The defensive index uses position-relative steals, blocks and rebounding, defended shots, lineup impact, team defense and matchup data. Its four-season evaluation is exploratory."),
  h3("TPVI Complete · research only"),
  p("Complete is withheld pending independent validation on new seasons, review of positional gaps and tests for historical coverage. No missing defensive score is replaced with zero."),
  tags$a(href="https://github.com/TallData/NBA-Stats", "Source and methodology"))
