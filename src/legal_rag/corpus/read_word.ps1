param([Parameter(Mandatory=$true)][string]$Source, [Parameter(Mandatory=$true)][string]$OutputPath)
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    $document = $word.Documents.Open($Source, $false, $true, $false)
    try {
        $document.Repaginate()
        $pageCount = $document.ComputeStatistics(2)
        $pageStarts = [System.Collections.Generic.List[int]]::new()
        for ($page = 1; $page -le $pageCount; $page++) {
            # wdGoToPage, wdGoToAbsolute. Pagination is queried once per page.
            $pageStarts.Add($document.GoTo(1, 1, $page).Start)
        }
        $paragraphs = [System.Collections.Generic.List[object]]::new()
        $ordinal = 0
        foreach ($paragraph in $document.Content.Paragraphs) {
            $ordinal++
            $range = $paragraph.Range
            $raw = $range.Text
            $text = $raw.TrimEnd([char[]]@(13,7))
            if ([string]::IsNullOrWhiteSpace($text)) { continue }
            $label = $range.ListFormat.ListString
            $start = $range.Start
            # Query the last content character, excluding paragraph and table terminators.
            $last = $range.End - ($raw.Length - $text.Length) - 1
            $firstIndex = $pageStarts.BinarySearch($start)
            $lastIndex = $pageStarts.BinarySearch([Math]::Max($start, $last))
            $firstPage = if ($firstIndex -ge 0) { $firstIndex + 1 } else { -bnot $firstIndex }
            $lastPage = if ($lastIndex -ge 0) { $lastIndex + 1 } else { -bnot $lastIndex }
            $paragraphs.Add([ordered]@{
                paragraph = $ordinal
                story_start = $start
                text = $text
                list_label = $label
                page_start = $firstPage
                page_end = $lastPage
            })
        }
        $payload = [ordered]@{
            word_version = $word.Version
            word_build = $word.Build
            page_count = $pageCount
            page_starts = $pageStarts
            paragraphs = $paragraphs
        }
        [IO.File]::WriteAllText($OutputPath, ($payload | ConvertTo-Json -Depth 4), [Text.UTF8Encoding]::new($false))
    } finally { $document.Close(0) }
} finally { $word.Quit() }
