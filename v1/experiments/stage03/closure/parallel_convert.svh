// A binary32 value large enough to cross either integer limit is already
// integral. Test the endpoints directly. Negative-to-unsigned still depends
// on whether the rounded magnitude is zero.
function automatic [36:0] convert(input cv2 s);
 logic incr,roundint,invalid,down;
 logic [31:0] sat,positive,negative,restored;
 logic [7:0] expfield,expnext;
 logic [22:0] candidate;
 begin
  incr=inc(s.signbit,s.mode,s.norm[8],s.norm[7],|s.norm[6:0]);
  expfield=(s.norm==0)?0:8'd158-{3'b0,s.lz};
  expnext=8'd159-{3'b0,s.lz};
  candidate=s.norm[30:8]+1'b1;
  roundint=inc(s.neg,s.mode,s.mag[0],s.guardbit,s.tail);
  positive=s.mag+1'b1;
  negative= -s.mag;
  restored=s.neg?(roundint?~s.mag:negative):(roundint?positive:s.mag);
  invalid=s.too_big||(s.uns?(s.neg&&((|s.mag)||roundint)):
             s.mag[31]&&(!s.neg||(|s.mag[30:0])));
  down=s.neg&&!s.nan;
  sat=s.uns?{32{!down}}:{down,{31{!down}}};
  case(s.code)
   9,10:convert={4'b0,|s.norm[7:0],s.signbit,
                 (incr&&(&s.norm[30:8]))?expnext:expfield,
                 incr?candidate:s.norm[30:8]};
   11,12:convert=invalid?{5'd16,sat}:{4'b0,s.guardbit||s.tail,restored};
   default:convert=s.other;
  endcase
 end
endfunction
