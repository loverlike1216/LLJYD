"""Register the byte read and decouple operand payload enables from dependency grants."""
import sys
from slot_owner import emit as slot_owner
from build import art, impl


def emit(directory):
    slot_owner(directory)
    path = directory / 'poc-09/src/probe.sv'
    rtl = path.read_text()
    start = rtl.index('    add_slot<=tail;')
    stop = rtl.index('\n\n', start)
    operands = rtl[start:stop]
    rtl = rtl[:start] + rtl[stop:]
    rtl = rtl.replace('   add_valid<=issue;', f'''   // Only add_valid authorizes the captured operands.
   add_valid<=issue;
{operands}''')
    rtl = rtl.replace(' logic store_q,read_q;', ''' logic store_q,read_q,byte_valid;
 logic [7:0] load_byte;''')
    rtl = rtl.replace('load?{24\'b0,load_data}', 'load?{24\'b0,load_byte}')
    rtl = rtl.replace('(!load||read_q)', '(!load||byte_valid)')
    rtl = rtl.replace('  store_q<=0;', '''  store_q<=0;
  // Read only after the head address is stable. Drain prior stores across kill.
  byte_valid<=read_q&&!rst&&!kill&&!retire;
  load_byte<=load_data;''')
    rtl = rtl.replace('assert(read_q&&load_addr==addr[head]);',
                      'assert(read_q&&byte_valid&&load_addr==addr[head]&&load_byte==load_data);')
    # The free tail can precharge its metadata. Neither head nor an occupied
    # slot can be changed while a non-accepted request is being examined.
    start = rtl.index('    delay_q[tail]<=')
    stop = rtl.index('\n', rtl.index('    kind[tail]<=', start))
    metadata = rtl[start:stop]
    rtl = rtl[:start] + rtl[stop:]
    rtl = rtl.replace('    tail<=tail+1\'b1;live[tail]<=1;complete[tail]<=0;rapid[tail]<=latency<=1;',
                      '    tail<=tail+1\'b1;live[tail]<=1;complete[tail]<=0;')
    rtl = rtl.replace('   if(issue)begin', f'''   if(!live[tail])begin
    rapid[tail]<=latency<=1;
{metadata}
   end
   if(issue)begin''')
    assert rtl.count('rapid[tail]<=') == 1 and '(!load||byte_valid)' in rtl
    assert 'load?{24\'b0,load_byte}' in rtl and 'byte_valid&&load_addr' in rtl
    path.write_text(rtl)


if __name__ == '__main__':
    {'emit': emit, 'impl': impl}[sys.argv[1]](art / 'drain')
