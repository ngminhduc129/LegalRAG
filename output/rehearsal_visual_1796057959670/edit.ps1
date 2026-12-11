param([string]$BuildDir)
$ErrorActionPreference='Stop'
$root=(Resolve-Path '.').Path
function rgbv($r,$g,$b){return [int]($r+256*$g+65536*$b)}
$navy=rgbv 20 53 69;$teal=rgbv 8 105 93;$light=rgbv 225 239 232;$amber=rgbv 166 72 39;$grey=rgbv 90 113 112
function byId($sl,$id){foreach($q in $sl.Shapes){if($q.Id -eq $id){return $q}};throw "Shape missing $id"}
function label($sl,$v,$x,$y,$w,$h,$sz,$color,$bold=$false){
 $t=$sl.Shapes.AddTextbox(1,$x,$y,$w,$h);$f=$t.TextFrame
 $f.MarginLeft=0;$f.MarginRight=0;$f.MarginTop=0;$f.MarginBottom=0;$f.AutoSize=0;$f.WordWrap=-1;$f.VerticalAnchor=3
 $f.TextRange.Text=$v;$f.TextRange.Font.Name='Arial';$f.TextRange.Font.Size=$sz;$f.TextRange.Font.Color.RGB=$color;if($bold){$f.TextRange.Font.Bold=-1}
 return $t
}
function line($sl,$x,$y,$xx,$yy,$arrow=$false){$v=$sl.Shapes.AddLine($x,$y,$xx,$yy);$v.Line.ForeColor.RGB=$grey;$v.Line.Weight=1.8;if($arrow){$v.Line.EndArrowheadStyle=3}}
function panel($sl,$msg,$x,$y,$w,$h){$q=$sl.Shapes.AddShape(1,$x,$y,$w,$h);$q.Fill.ForeColor.RGB=$light;$q.Line.Visible=0;$null=label $sl $msg ($x+10) ($y+2) ($w-20) ($h-4) 16 $navy $true}
function noteEdit($sl,$a,$b){$nr=$sl.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange;$old=$nr.Text;if(!$old.Contains($a)){throw "Missing note text: $a"};$nr.Text=$old.Replace($a,$b)}
function reveal($sl,$shape,$trigger){$fx=$sl.TimeLine.MainSequence.AddEffect($shape,1,0,$trigger)}
$src=Join-Path $root 'output/baocao_legalrag/LegalRAG-15-Minute-Progress-Briefing-EN-Rehearsal.pptx'
$dst=Join-Path $BuildDir 'candidate.pptx';Copy-Item -LiteralPath $src -Destination $dst -Force
$app=New-Object -ComObject PowerPoint.Application
$deck=$app.Presentations.Open($dst,0,0,0)
try{
$sl=$deck.Slides.Item(2)
foreach($q in $sl.Shapes){if($q.Id -in (4..36)){$q.Top=$q.Top+32}}
$null=label $sl 'Preparing the documents' 43 164 475 30 20 $teal $true
$null=label $sl 'Answering a question' 555 164 360 30 20 $teal $true
line $sl 546 170 546 248
line $sl 546 364 546 418
(byId $sl 22).TextFrame.TextRange.Text='Search indexes'
$q=byId $sl 31;$q.Line.Visible=-1;$q.Line.ForeColor.RGB=$amber;$q.Line.Weight=2;$q.Line.DashStyle=4
noteEdit $sl '[Point to the two boxes on the left.]' '[Point to “Preparing the documents” on the left.] We prepare the documents before anyone asks a question.'
noteEdit $sl '[Follow the arrows toward retrieval.]' '[Follow the arrows to the search indexes at the boundary. Then point to “Answering a question” and the incoming user question.]'
noteEdit $sl 'The final box is answer generation.' 'The dashed box on the right is answer generation.'
$sl=$deck.Slides.Item(5);$q=byId $sl 4;$q.Width=570
$null=label $sl 'Why a correct label can still fail' 638 177 276 52 19 $navy $true
$null=label $sl 'Decree 12/2022 · PDF page 80' 638 225 278 23 14 $grey
foreach($entry in @(@('OCR path','Chapter II',251,$amber),@('DOCX reference','Chapter V',338,$teal))){
 $tag,$chapter,$y,$col=$entry;$null=label $sl $tag 640 $y 260 19 13 $col $true
 $null=label $sl $chapter 650 ($y+22) 140 25 19 $navy $true
 $cx=if($chapter -eq 'Chapter II'){731}else{730};$circle=$sl.Shapes.AddShape(9,($cx-6),($y+20),30,29);$circle.Fill.Visible=0;$circle.Line.ForeColor.RGB=$col;$circle.Line.Weight=1.8
 line $sl 659 ($y+49) 659 ($y+62);line $sl 659 ($y+62) 675 ($y+62) $true
 $null=label $sl 'Section 2' 685 ($y+48) 150 26 17 $navy
}
noteEdit $sl 'Imagine that the system reads “Section Two” correctly but places it under the wrong chapter.' '[Point to the two paths on the right.] On page 80 of Decree 12 of 2022, OCR read “Section Two” correctly. But a cross-reference on an earlier page led the scorer to attach it to Chapter Two. The Word reference places the same section under Chapter Five.'
$sl=$deck.Slides.Item(7);(byId $sl 4).Delete()
panel $sl "Labor Code 45/2019/QH14`rOne Word edition" 48 250 206 83
panel $sl "Read DOCX`r982 passages" 316 190 226 78
panel $sl "Export to PDF, then read`r983 passages" 316 319 226 78
panel $sl "Same BM25 settings`rSame 60 development questions" 622 244 282 96
line $sl 254 291 276 291;line $sl 276 229 276 358;line $sl 276 229 314 229 $true;line $sl 276 358 314 358 $true
line $sl 542 229 581 229;line $sl 542 358 581 358;line $sl 581 229 581 358;line $sl 581 291 620 291 $true
noteEdit $sl '[Point to 982 and 983 in the table.]' '[Trace both branches from the same Word edition. Point to 982 on the DOCX branch and 983 on the PDF branch. Follow both into the shared BM25 settings.]'
noteEdit $sl 'So the input format made a small difference during indexing.' 'For reference, both branches used underthesea 9.5.0, with BM25 k1 at 1.5 and b at 0.75. So the input format made a small difference during indexing.'
$sl=$deck.Slides.Item(9)
foreach($id in 5,7){
 $q=byId $sl $id;$left=$q.Left;$q.Delete()
 $img=if($id -eq 5){'pdf-detail.png'}else{'word-detail.png'}
 $q=$sl.Shapes.AddPicture((Join-Path $BuildDir $img),0,-1,$left,200,417,71)
 $q.Name=if($id -eq 5){'Original PDF detail'}else{'Word print detail'}
}
foreach($id in 8,9,10,11){$q=byId $sl $id;$q.Top=$q.Top+5}
reveal $sl (byId $sl 4) 1
reveal $sl ($sl.Shapes.Item('Original PDF detail')) 2
reveal $sl (byId $sl 6) 2
reveal $sl ($sl.Shapes.Item('Word print detail')) 2
reveal $sl (byId $sl 8) 1
foreach($id in 9,10,11){reveal $sl (byId $sl $id) 2}
reveal $sl (byId $sl 12) 1
reveal $sl (byId $sl 13) 2
noteEdit $sl '[Pause so the audience can compare the two images.]' '[Click 1: reveal the two enlarged source excerpts. Pause so the audience can compare the start of each heading.]'
noteEdit $sl '[Point to the red circle below the images. Pause briefly.]' '[Click 2: reveal the raw OCR line. Point to the vertical bar inside the red circle and pause briefly.]'
noteEdit $sl '[Point to the “Raw PDF” row.]' '[Click 3: reveal the results table. Point to the “Raw PDF” row.]'
foreach($n in 2,5,7,9){
 $t=$deck.Slides.Item($n).NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange
 $t.Font.Bold=0;$t.Font.Italic=0;$t.Lines(1,1).Font.Bold=-1
 foreach($m in [regex]::Matches($t.Text,'\[[^\]]+\]')){$t.Characters($m.Index+1,$m.Length).Font.Italic=-1}
}
$deck.Save()
foreach($i in 2,5,7,9){$deck.Slides.Item($i).Export((Join-Path $BuildDir "slide-$i.png"),'PNG',960,540)}
}finally{$deck.Close();$app.Quit()}
